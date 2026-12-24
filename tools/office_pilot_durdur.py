"""D-254: kartin saglayici oturumunu operator onayiyla sonlandirir. Yalniz GET ve DELETE yapar; yeni oturum acmaz."""
import calendar
import http.client
import json
import os
import re
import sys
import threading
import time
from contextlib import suppress

import office_pilot as pilot
import office_pilot_review as review
import office_pilot_sync as sync
import office_stream as stream

SOKET, SURE, KONTROL, ARA, PENCERE, GOVDE = 15, 90, 3, 2, 900, 262144
KAPANIS = 5  # sn; kapanis okumasinin soket siniri, konsol yaniti bekler
RET = {"kayit_yok": "Kart kapatılmadı: bu görevin günlük kaydı bulunamadı, oturum denetlenemedi. not_created seçmeyin; "
                    "D-210 kılavuzundaki 'Günlük kaydı yok' adımlarını izleyin.",
       "kart_degisti": "Kart kapatılmadı: denetim sürerken kart değişti. Kartı yeniden seçip güncel durumuna bakın.",
       "denetim_yok": "Kart kapatılmadı: bu istekte oturum sağlayıcıdan denetlenmedi. Kartı yeniden seçip bir kez daha deneyin.",
       "durdurma_suruyor": "Kart kapatılmadı: bu oturum için durdurma sürüyor. Durdurma bitince kartı yeniden seçip deneyin.",
       "bitis_gorulmedi": "Kart kapatılmadı: ofis bu oturumun bittiğini görmedi. Sağlayıcıda bittiğini gördüyseniz kartı yeniden seçip "
                          "bunu beyan ederek kapatın."}
ALANLAR = {"mode", "journal_id", "event_seq", "event_sha256", "source_sha"}
BEYAN, BEYAN_VAKA = "saglayicida_goruldu", "durdur-beyan-"
BITIS = ("exit", "error")
DURUMLAR = {"new", "claimed", "running", "resuming", "suspended", *BITIS}
AYRINTI = {"working", "waiting_for_user", "waiting_for_approval", "finished", "inactivity", "user_request", "error", *pilot.KOTA}
KILIT, OKUMA = threading.Lock(), threading.local()  # OKUMA.hata: bu is parcacigindaki son okumanin istisna tipi
SURUYOR, DENEME, SONUC = set(), {}, {}  # surec bellegi: oturumlar, oturum basina deneme, gorev basina sonuc (yoksa diskteki izden)
ACILIS, ILK = stream._now(), {}  # surecin acilisi; gorev basina ilk olay zamani (degismez, bir kez okunur)


def kurulus():
    return os.environ.get("DEVIN_ORG_ID", "")


def onekli(sid):
    return sid if sid.startswith("devin-") else "devin-" + sid


def istek(method, sid, sure=SOKET):
    """(HTTP kodu, govde). (None, None): sure doldu, yanit yok, yarim, bozuk ya da siniri asti. DELETE govdesi okunmaz.
    GET, api() gibi karttaki kimligi oldugu gibi gonderir; DELETE belgedeki `devin-` onekli bicimi kullanir.
    Yutulan istisnanin yalniz tip adi OKUMA.hata'ya yazilir."""
    if method not in ("GET", "DELETE"):
        raise ValueError("method")
    if not pilot.SESSION.fullmatch(sid):
        raise ValueError("session")
    key = os.environ.get("DEVIN_API_KEY")
    if not re.fullmatch(r"org-[a-f0-9]{32}", kurulus()) or not key:
        raise PermissionError("api_unavailable")
    if sure <= 0:
        return None, None
    conn = http.client.HTTPSConnection("api.devin.ai", timeout=max(1, min(SOKET, sure)))
    try:
        conn.request(method, f"/v3/organizations/{kurulus()}/sessions/{sid if method == 'GET' else onekli(sid)}", None, {"Authorization": "Bearer " + key})
        yanit = conn.getresponse()
        if method == "DELETE" or yanit.status != 200:
            return yanit.status, None
        ham = yanit.read(GOVDE + 1)
        data = json.loads(ham) if len(ham) <= GOVDE else None
        return (200, data) if isinstance(data, dict) else (None, None)
    except (OSError, http.client.HTTPException, ValueError, RecursionError) as e:
        OKUMA.hata = type(e).__name__
        return None, None
    finally:
        conn.close()


def hedef(body):
    """Durdurulabilir kart ya da None. Uc alan hedef kaydindan, source_sha karttan denetlenir."""
    with pilot.locked() as (_, (cards, targets, _)):
        card, kayit = cards.get(body["task_id"]), targets.get(body["task_id"])
    if (not card or not kayit or type(body["event_seq"]) is not int or body["source_sha"] != card["source_sha"]
            or any(body[k] != kayit[k] for k in ("journal_id", "event_seq", "event_sha256"))):
        return None
    uygun = card["verification"] == "pending" if card["state"] == "IN_PROGRESS" else (
        card["state"] == "ON_HOLD" and card["verification"] in pilot.UNCERTAIN)
    return dict(card) if uygun and card["session_id"] else None


def zaman(deger, ilk, son):
    """created_at birimi belgede yok: saniye ya da milisaniye kabul edilir. Donus: sn, ms, uygun_degil, yok."""
    if deger is None:
        return "yok"
    if type(deger) in (int, float):
        for ad, carpan in (("sn", 1), ("ms", 1000)):
            if (ilk - PENCERE) * carpan <= deger <= (son + PENCERE) * carpan:
                return ad
    return "uygun_degil"


def bizim(card, data):
    sid = data.get("session_id")
    return data.get("org_id") == kurulus() and isinstance(sid, str) and onekli(sid) == onekli(card["session_id"])


def sonuc_var(card, data):
    """Bekleyen kart icin evaluate'in kabul edecegi gecerli cikti. Olculemezse False: durdurma engellenmez."""
    durum, ayrinti = data.get("status"), data.get("status_detail")
    try:
        return (card["verification"] == "pending"
                and (durum == "running" and ayrinti in ("finished", "waiting_for_user")
                     or durum == "suspended" and ayrinti == "inactivity" or pilot.erken_bitti(durum, ayrinti))
                and pilot.cikti_gecerli(card, data.get("structured_output")))
    except Exception:
        return False


def iz_yolu(task):
    import office_control as control
    return control.token_dir() / "pilot-durdur" / pilot.journal_id() / task


def iz_birak(task):
    """D-264: DELETE'ten hemen once, gunluk disinda kalici iz. En iyi caba: yazilamamasi durdurmayi engellemez."""
    try:
        with suppress(FileExistsError), iz_yolu(task).open("x", encoding="ascii") as f:
            f.write(stream._now() + "\n")
            f.flush()
            os.fsync(f.fileno())
    except Exception:
        yaz(": %s iz_yazilamadi" % task)


def kayit(task):
    """KILIT altinda cagrilir. Bellek bossa (servis yeniden acildi) izin varligi yeter; icerigi okunmaz."""
    if not task:
        return {}  # D-205 ve inceleme kartinin incelemesi olmaz
    if task not in SONUC:
        try:
            iz_yolu(task).lstat()
        except FileNotFoundError:
            return {}
        except OSError:
            pass  # okunamayan iz yok sayilmaz
        SONUC[task] = dict(durum="belirsiz", gonderildi=True, bitti=False, cikti=False)
    return SONUC[task]


def ayarla(s, **alan):
    with KILIT:
        s.update(alan)


def isle(card, data, s):
    """Karti mevcut evaluate yolu yazar. Esitleme acikken yerel yazim yok, bulut bir kez tetiklenir.
    Izleyici once yazdiysa hata beklenir ve sessizdir; kart hala bekliyorsa `yazilamadi` bunu ekrana tasir."""
    if card["verification"] != "pending":
        return
    kaldi = True
    with suppress(Exception):
        if sync.enabled():
            sync.dispatch()
            kaldi = False
        else:
            with suppress(Exception):
                pilot.evaluate(dict(card), dict(data, session_id=card["session_id"]))
            kaldi = pilot.card_for(card["task_id"])["verification"] == "pending"
    ayarla(s, yazilamadi=kaldi)


def sozcuk(deger, bilinen):
    return "yok" if deger is None else deger if isinstance(deger, str) and deger in bilinen else "taninmadi"


def yaz(metin):
    with suppress(Exception):
        print("pilot durdur" + metin, file=sys.stderr, flush=True)


def uygula(card, saat=time.monotonic, bekle=time.sleep):
    """En cok bir DELETE. Sonuc yalniz GET'ten okunur; `gonderildi` ve `bitti` sonraki denemelerde korunur."""
    task, sid, son_an = card["task_id"], card["session_id"], saat() + SURE
    try:
        anlar = [calendar.timegm(time.strptime(e.ts, "%Y-%m-%dT%H:%M:%SZ")) for e in pilot.events() if e.task_id == task][:2]
        pilot.require(anlar)
    except Exception as exc:
        raise ValueError("pilot_unavailable") from exc  # 503; saglayiciya istek gitmedi
    with KILIT:
        s = SONUC[task] = dict(kayit(task) or dict(gonderildi=False, bitti=False, cikti=False))
        s.update(durum="belirsiz" if s["gonderildi"] else "ulasilamadi")
    pilot.metin_dizini(iz_yolu(task))  # ilk seferde Windows ACL sureci; okumalardan once
    olcum, data = dict.fromkeys(("del", "get", "zaman")), {}

    def oku():
        olcum["get"], yanit = istek("GET", sid, son_an - saat())
        return yanit

    try:
        ilk = oku()
        if ilk is None:
            ayarla(s, durum={401: "yetki_yok", 403: "yetki_yok", 404: "bulunamadi", 429: "hiz_siniri"}.get(olcum["get"], s["durum"]))
            return
        data = ilk
        olcum["zaman"] = zaman(data.get("created_at"), anlar[0], anlar[-1])
        if not bizim(card, data) or olcum["zaman"] not in ("sn", "ms"):
            ayarla(s, durum="kimlik_uyusmuyor")
            return
        bitti, cikti = data.get("status") in BITIS, sonuc_var(card, data)
        if bitti or cikti:
            ayarla(s, bitti=bitti, cikti=cikti,
                   durum="sonuc_hazir" if cikti else "durduruldu" if s["gonderildi"] else "zaten_bitmis")
            return isle(card, data, s)
        ayarla(s, bitti=False, cikti=False)
        if son_an - saat() < SOKET:
            return
        iz_birak(task)
        ayarla(s, gonderildi=True, durum="belirsiz")
        sil = olcum["del"] = istek("DELETE", sid, son_an - saat())[0]
        if sil in (401, 403):
            ayarla(s, durum="yetki_yok")
            return
        if sil is not None and 200 <= sil < 300:
            ayarla(s, durum="istek_kabul")
        elif sil == 429:
            ayarla(s, durum="hiz_siniri")
        for tur in range(KONTROL):
            if tur:
                bekle(ARA)
            if saat() >= son_an:
                break
            yeni = oku()
            if yeni is not None and bizim(card, yeni):
                data = yeni
                bitti = data.get("status") in BITIS
                ayarla(s, bitti=bitti, cikti=sonuc_var(card, data), durum="durduruldu" if bitti else s["durum"])
                if bitti:
                    break
        if s["bitti"] or s["cikti"]:
            isle(card, data, s)
    except PermissionError:
        ayarla(s, durum="ayar_eksik")
    except Exception:
        pass  # durum son bilinen haliyle kalir; DELETE denendiyse `gonderildi` bunu soyler
    finally:
        yaz(" olcum: del=%s get=%s durum=%s ayrinti=%s zaman=%s" % (
            olcum["del"] or "yok", olcum["get"] or "yok", sozcuk(data.get("status"), DURUMLAR),
            sozcuk(data.get("status_detail"), AYRINTI), olcum["zaman"] or "yok"))


def onceki_surec(card):
    """O-2: gorevi bu surecten once acilmis belirsiz kart. Eski surec DELETE gondermis olabilir ve bellek silinmistir."""
    if not card or card["verification"] not in pilot.UNCERTAIN or not card["session_id"]:
        return False
    task = card["task_id"]
    if task not in ILK:
        for e in pilot.events():
            ILK.setdefault(e.task_id, e.ts)
    return ILK[task] < ACILIS


def gorunum(card):
    """Ekran degeri her okumada guncel karttan turer. Durdurma yoksa None. Kapanmis kart verilmez."""
    with KILIT:
        s, surer = dict(kayit(card["task_id"])), card["session_id"] in SURUYOR
    karar = card["verification"]
    if not (s or surer):
        if not onceki_surec(card):
            return None
        s = {"durum": "acilis_oncesi"}
    durum, bitti = s.get("durum"), bool(s.get("bitti"))
    if surer:
        durum, adim = "suruyor", "bekle"
    elif karar in ("operator_review", "verified"):
        durum, adim = "sonuc_geldi", "karar" if karar == "operator_review" else "incele"
    elif karar != "pending" and karar not in pilot.UNCERTAIN:
        durum, adim = "sonuc_gecersiz", "yok"
    elif not bitti:
        adim = "saglayici"
    else:
        adim = "kapat" if card["state"] == "ON_HOLD" else "bulut" if sync.enabled() else "bekle"
    return dict(durum=durum, adim=adim, gonderildi=bool(s.get("gonderildi")), bitti=bitti, cikti=bool(s.get("cikti")),
                yazilamadi=karar == "pending" and bool(s.get("yazilamadi")))


def alanlar(card):
    """/pilot yanitina eklenir; durdurma yoksa bos. stop_review: bu gorevin incelemesi durdurulmustu."""
    if not card or card.get("closure"):
        return {}
    stop = gorunum(card)
    with KILIT:
        inceleme = dict(kayit(review.kimlik(card["task_id"])))
    return dict({"stop": stop} if stop else {}, **({"stop_review": True} if inceleme.get("gonderildi") else {}))


def vaka_uygun(body):
    """O-1: kayitta ayri alan yok; beyanli kapanis yalniz vaka numarasindan taninir, bu yuzden onek iki yonde de zorunlu."""
    vaka = body["evidence_ref"]
    return vaka.startswith(BEYAN_VAKA + body["task_id"]) if "bitis" in body else not vaka.startswith(BEYAN_VAKA)


def kimlik_denetlenir(card):
    """D-270: kimligi hic yazilmamis ya da saglayicinin baska kimlikle yanitladigi belirsiz kart."""
    return bool(card) and card["verification"] in pilot.UNCERTAIN and (
        not card["session_id"] or card["verification"] == "session_mismatch")


def bitis_oku(task, sid):
    """Yazilan oturumu bir kez okur. "": bitmis. Kurulus, kimlik, acilis zamani ve bitis tutmazsa ya da okunamazsa neden doner."""
    kod, data, an, neden = None, {}, None, "dogrulanamadi"
    OKUMA.hata = ""
    try:
        ilk = next((e.ts for e in pilot.events() if e.task_id == task), None)
        if ilk is None:
            neden = "kayit_yok"
        else:
            ilk = calendar.timegm(time.strptime(ilk, "%Y-%m-%dT%H:%M:%SZ"))
            kod, yanit = istek("GET", onekli(sid), KAPANIS)
            data = yanit or {}
            an = zaman(data.get("created_at"), ilk, ilk)
            if bizim(dict(session_id=sid), data) and an in ("sn", "ms") and data.get("status") in BITIS:
                neden = ""
    except Exception as e:
        OKUMA.hata = type(e).__name__
    yaz(": %s kapanis denetimi: get=%s durum=%s zaman=%s %s%s" % (
        task, kod or "yok", sozcuk(data.get("status"), DURUMLAR), an or "yok", neden or "bitmis",
        " istisna=" + OKUMA.hata if OKUMA.hata else ""))
    return neden


def denetlenir(body, card):
    sid = body["provider_session_id"]
    return body["outcome"] == "terminated" and bool(sid) and kimlik_denetlenir(card) and card["session_id"] in (None, sid)


def denetle(body):
    """D-270 ilk faz, pilot.LOCK DISINDA cagrilir: (okunan kart ve hedef, neden). Denetim gerekmiyorsa None."""
    kart = pilot.lookup(body["task_id"])[:2]
    if body["outcome"] == "terminated" and not kart[0]:
        return kart, "kayit_yok"
    with KILIT:
        surer = body["provider_session_id"] in SURUYOR
    return None if surer or not denetlenir(body, kart[0]) else (kart, bitis_oku(body["task_id"], body["provider_session_id"]))


def engel(body, denetim):
    """Kapanis kapisi, pilot.LOCK altinda ve agsiz; ret nedeni ya da False. Durdurma surerken her zaman; bitisi gorulmeyen ya da
    onceki surecten kalan kartta beyan yoksa kapali. D-270: denetim yoksa ya da kart o arada degistiyse de kapali; beyan yerine gecmez.
    Degismeyen kartta saglayicinin dogruladigi bitis yeter: durdurma izi ve onceki surec artik beyan istemez."""
    with KILIT:
        s, surer = dict(kayit(body["task_id"])), body["provider_session_id"] in SURUYOR
    if surer:
        return "durdurma_suruyor"
    kart = pilot.lookup(body["task_id"])[:2]
    if denetim or denetlenir(body, kart[0]):
        if not denetim:
            return "denetim_yok"
        return "kart_degisti" if denetim[0] != kart else denetim[1] or False
    if s.get("bitti") or "bitis" in body:
        return False
    return "bitis_gorulmedi" if s.get("gonderildi") or onceki_surec(kart[0]) else False


def ret_alani(neden):
    return {"tail": RET[neden]} if neden in RET else {}


def niyet(body, session, pairing):
    """Ilk istek hedefi denetler ve onay ister; ikincisi yeniden denetler, onayi tuketir ve durdurur."""
    with pilot.LOCK:
        card = hedef(body)
        if not card:
            pairing.authorize(session, {}, False)
            return 409, {"error": "closure_conflict"}
        sid, task = card["session_id"], card["task_id"]
        with KILIT:
            if sid in SURUYOR:
                return 409, {"error": "pilot_busy"}
        body["deneme"] = DENEME.get(sid, 0)  # biten deneme diger sekmelerin bekleyen onayini gecersizlestirir
        onay = pairing.authorize(session, body, True)
        if onay:
            return onay
        with KILIT:
            SURUYOR.add(sid)
            DENEME[sid] = body["deneme"] + 1
    try:
        uygula(card)
    finally:
        with KILIT:
            SURUYOR.discard(sid)
    with suppress(Exception):
        yeni = pilot.card_for(task)
        card = card if yeni.get("closure") else yeni  # bu arada kapandiysa durdurulan kart gosterilir
    stop = gorunum(card)
    yaz(": %s %s%s" % (task, stop["durum"], " karta_yazilamadi" if stop["yazilamadi"] else ""))
    return 200, {"kind": "pilot", "exit": int(card["state"] == "ON_HOLD"), "card": card, "stop": stop}
