"""D-254: kartin saglayici oturumunu operator onayiyla sonlandirir. Yalniz GET ve DELETE yapar; yeni oturum acmaz."""
import calendar
import http.client
import json
import os
import re
import stat
import sys
import threading
import time
from contextlib import suppress

import office_pilot as pilot
import office_pilot_review as review
import office_pilot_sync as sync
import office_stream as stream

SOKET, SURE, KONTROL, ARA, PENCERE, GOVDE = 15, 90, 3, 2, 900, 262144
ALANLAR = {"mode", "journal_id", "event_seq", "event_sha256", "source_sha"}
BEYAN, BEYAN_VAKA = "saglayicida_goruldu", "durdur-beyan-"
BITIS = ("exit", "error")
DURUMLAR = {"new", "claimed", "running", "resuming", "suspended", *BITIS}
AYRINTI = {"working", "waiting_for_user", "waiting_for_approval", "finished", "inactivity", "user_request", "error", *pilot.KOTA}
KILIT = threading.Lock()
SURUYOR, DENEME, SONUC = set(), {}, {}  # surec bellegi: oturumlar, oturum basina deneme, gorev basina sonuc (yoksa diskteki izden)
IZIN = set()  # izni bu surecte kurulmus ya da dogrulanmis iz dizinleri
RED = re.compile(r"[0-9TZ:-]{20}\n(?:red=(?:yetki_yok|hiz_siniri)\ntekrar\n)*(?:red=(yetki_yok|hiz_siniri)\n)?")  # denenen her DELETE kesin reddedildi
ACILIS, ILK = stream._now(), {}  # surecin acilisi; gorev basina ilk olay zamani (degismez, bir kez okunur)


def kurulus():
    return os.environ.get("DEVIN_ORG_ID", "")


def onekli(sid):
    return sid if sid.startswith("devin-") else "devin-" + sid


def istek(method, sid, sure=SOKET):
    """(HTTP kodu, govde). (None, None): sure doldu, yanit yok, yarim, bozuk ya da siniri asti. DELETE govdesi okunmaz.
    GET, api() gibi karttaki kimligi oldugu gibi gonderir; DELETE belgedeki `devin-` onekli bicimi kullanir."""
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
    except (OSError, http.client.HTTPException, ValueError, RecursionError):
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


def iz_dizini(path):  # yeni dizinin izni burada kurulur; var olanin izni durdurmadan SONRA iz_izni ile denetlenir
    import office_control as control
    for d in (path.parents[2], path.parents[1], path.parent):
        with suppress(Exception):
            d.mkdir(mode=0o700)  # varsa FileExistsError: izne dokunulmaz
            if control._is_nt():
                control.protect_directory(d)
                IZIN.add(d)


def iz_izni(task):
    """Izni kurulamamis iz dizinini onarir. DELETE'ten sonra cagrilir: PowerShell suresi durdurmayi geciktirmez.
    Basarisizsa IZIN'e girmez, sonraki durdurmada yeniden denenir. Ortak token dizinine dokunulmaz."""
    import office_control as control
    with suppress(Exception):
        path = iz_yolu(task)
        kalan = [d for d in (path.parents[1], path.parent) if d not in IZIN and d.is_dir()] if control._is_nt() else []
        if control.win_acl_verify_many(kalan, owner=True):
            return IZIN.update(kalan)
        for d in kalan:
            try:
                control.protect_directory(d)
                IZIN.add(d)
            except Exception:
                yaz(": iz_izni_kurulamadi")


def iz_ekle(path, kip, metin):
    with path.open(kip, encoding="ascii", newline="\n") as f:
        f.write(metin)
        f.flush()
        os.fsync(f.fileno())


def iz_oku(path):
    """Izdeki kesin red durumu; "" = henuz red yok, None = belirsiz, bozuk ya da okunamadi."""
    with suppress(OSError, ValueError):
        with path.open("r", encoding="ascii", newline="") as f:
            m = RED.fullmatch(f.read(4097))
        return (m[1] or "") if m else None


def iz_birak(task, onceki=False):
    """D-264: DELETE'ten hemen once, gunluk disinda kalici iz. En iyi caba: yazilamamasi durdurmayi engellemez.
    `onceki`: bu surec daha once DELETE denedi. Donus: (iz var, onceki denemelerin hepsi kesin reddedildi ya da hic yok)."""
    try:
        path = iz_yolu(task)
        try:
            iz_ekle(path, "x", stream._now() + "\n")
            return True, not onceki  # izi olmayan onceki deneme belirsizdir
        except FileExistsError:
            red = iz_oku(path)
            if red != "":  # red var ya da okunamadi: eski red yeni denemeyi anlatmaz
                iz_ekle(path, "a", "tekrar\n")
            return True, bool(red)
    except Exception:
        yaz(": %s iz_yazilamadi" % task)
        return False, False


def iz_tamamla(task, s):
    """DELETE oncesi yazilamayan izi sonradan yazar (yalniz zaman: yeniden acilista "belirsiz"). Yazilana kadar ekran uyarir."""
    with suppress(Exception):
        path = iz_yolu(task)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            iz_ekle(path, "x", stream._now() + "\n")
        except FileExistsError:
            if iz_oku(path) != "":
                iz_ekle(path, "a", "tekrar\n")
        ayarla(s, iz_yok=False)


def kayit(task):
    """KILIT altinda cagrilir. Bellek bossa (servis yeniden acildi) izin varligi "gonderildi" demektir;
    icerik yalniz ekrandaki red nedenini verir, kapanis kapisini degistirmez."""
    if not task:
        return {}  # D-205 ve inceleme kartinin incelemesi olmaz
    if task not in SONUC:
        try:
            bilgi = iz_yolu(task).lstat()
        except FileNotFoundError:
            return {}
        except ValueError:
            return {}  # journal gecersizse iz de kurulamaz; /pilot 503'e dusmez
        except OSError:
            # gecici okuma hatasi: bu cagri yine fail-closed "belirsiz" doner ama SONUC'a yazilmaz;
            # hata gecince kart surec boyu 409 engeli almaz (D-264 curutme DUSUK-1)
            return dict(durum="belirsiz", gonderildi=True, bitti=False, cikti=False, gecici=True)
        red = iz_oku(iz_yolu(task)) if stat.S_ISREG(bilgi.st_mode) else None
        SONUC[task] = dict(durum=red or "belirsiz", gonderildi=True, bitti=False, cikti=False)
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
        k = kayit(task) or dict(gonderildi=False, bitti=False, cikti=False)
        gecici_mi = bool(k.pop("gecici", False))
        if gecici_mi:
            # gecici okuma hatasindan miras 'gonderildi' bu denemeye TASINMAZ: yalniz gercekten gonderilen
            # DELETE ya da var olan iz kalici olur; deneme erken biterse kart surec boyu belirsiz kalmaz
            k = dict(gonderildi=False, bitti=False, cikti=False)
        s = SONUC[task] = dict(k)
        s.update(durum="belirsiz" if s["gonderildi"] else "ulasilamadi")
    iz_dizini(iz_yolu(task))  # ilk seferde Windows ACL sureci; okumalardan once
    olcum, data = dict.fromkeys(("del", "get", "zaman")), {}

    def oku():
        olcum["get"], yanit = istek("GET", sid, son_an - saat())
        return yanit

    try:
        ilk = oku()
        if ilk is None:
            ayarla(s, durum={401: "yetki_yok", 403: "yetki_yok", 404: "bulunamadi", 429: "hiz_siniri"}.get(olcum["get"], s["durum"]))
            return dict(s)
        data = ilk
        olcum["zaman"] = zaman(data.get("created_at"), anlar[0], anlar[-1])
        if not bizim(card, data) or olcum["zaman"] not in ("sn", "ms"):
            ayarla(s, durum="kimlik_uyusmuyor")
            return dict(s)
        bitti, cikti = data.get("status") in BITIS, sonuc_var(card, data)
        if bitti or cikti:
            ayarla(s, bitti=bitti, cikti=cikti,
                   durum="sonuc_hazir" if cikti else "durduruldu" if s["gonderildi"] else "zaten_bitmis")
            isle(card, data, s)
            return dict(s)
        ayarla(s, bitti=False, cikti=False)
        if son_an - saat() < SOKET:
            return dict(s)
        iz_var, ilk_red = iz_birak(task, s["gonderildi"])
        ayarla(s, gonderildi=True, durum="belirsiz", iz_yok=not iz_var)
        sil = olcum["del"] = istek("DELETE", sid, son_an - saat())[0]
        if iz_var and ilk_red and sil in (401, 403, 429):
            with suppress(Exception):  # yazilamazsa yeniden acilista "belirsiz" gorunur
                iz_ekle(iz_yolu(task), "a", "red=%s\n" % ("hiz_siniri" if sil == 429 else "yetki_yok"))
        if sil in (401, 403):
            ayarla(s, durum="yetki_yok")
            return dict(s)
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
        if gecici_mi and not s.get("gonderildi"):
            # gecici hata ile baslayan deneme DELETE gondermeden bitti: girdi kalici KALMASIN,
            # sonraki kayit() diski yeniden okur (iz varsa gonderilmis DELETE unutulmaz, yoksa kart temiz)
            with KILIT:
                if SONUC.get(task) is s:
                    del SONUC[task]
        yaz(" olcum: del=%s get=%s durum=%s ayrinti=%s zaman=%s" % (
            olcum["del"] or "yok", olcum["get"] or "yok", sozcuk(data.get("status"), DURUMLAR),
            sozcuk(data.get("status_detail"), AYRINTI), olcum["zaman"] or "yok"))
    return dict(s)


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
        asil, surer = kayit(card["task_id"]), card["session_id"] in SURUYOR
        s = dict(asil)
    if s.get("iz_yok") and not surer:
        iz_tamamla(card["task_id"], asil)
        s = dict(asil)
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
    return dict({"iz_yok": True} if s.get("iz_yok") else {}, durum=durum, adim=adim, gonderildi=bool(s.get("gonderildi")), bitti=bitti, cikti=bool(s.get("cikti")),
                yazilamadi=karar == "pending" and bool(s.get("yazilamadi")))


def alanlar(card):
    """/pilot yanitina eklenir; durdurma yoksa bos. stop_review: bu gorevin incelemesi durdurulmustu."""
    if not card or card.get("closure"):
        return {}
    stop = gorunum(card)
    rk, rc = review.kimlik(card["task_id"]), None
    if rk:
        with suppress(Exception):
            rc = pilot.card_for(rk)
    with KILIT:
        inceleme = dict(kayit(rk))
        rsurer = bool(rc and rc.get("session_id") in SURUYOR)
    return dict({"stop": stop} if stop else {}, **({"stop_review": True} if inceleme.get("gonderildi") or rsurer else {}))


def vaka_uygun(body):
    """O-1: kayitta ayri alan yok; beyanli kapanis yalniz vaka numarasindan taninir, bu yuzden onek iki yonde de zorunlu."""
    vaka = body["evidence_ref"]
    return vaka.startswith(BEYAN_VAKA + body["task_id"]) if "bitis" in body else not vaka.startswith(BEYAN_VAKA)


def engel(body):
    """Kapanis kapisi: durdurma surerken her zaman; bitisi gorulmeyen ya da onceki surecten kalan kartta beyan yoksa kapali."""
    with KILIT:
        s, surer = dict(kayit(body["task_id"])), body["provider_session_id"] in SURUYOR
    if surer or s.get("bitti") or "bitis" in body:
        return surer
    return bool(s.get("gonderildi")) or onceki_surec(pilot.card_for(body["task_id"]))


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
        deneme = uygula(card) or {}
    finally:
        with KILIT:
            SURUYOR.discard(sid)
    iz_izni(task)
    with suppress(Exception):
        yeni = pilot.card_for(task)
        card = card if (not yeni or yeni.get("closure")) else yeni  # bu arada kapandiysa durdurulan kart gosterilir
    stop = gorunum(card) or dict(dict.fromkeys(("gonderildi", "bitti", "cikti", "yazilamadi"), False), **dict(deneme, durum=deneme.get("durum") or "ulasilamadi", adim="saglayici"))
    yaz(": %s %s%s" % (task, stop["durum"], " karta_yazilamadi" if stop["yazilamadi"] else ""))
    return 200, {"kind": "pilot", "exit": int(card["state"] == "ON_HOLD"), "card": card, "stop": stop}
