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

SOKET, SURE, KONTROL, ARA, PENCERE, GOVDE = 15, 90, 3, 2, 900, 262144
ALANLAR = {"mode", "journal_id", "event_seq", "event_sha256", "source_sha"}
BEYAN = "saglayicida_goruldu"
BITIS = ("exit", "error")
DURUMLAR = {"new", "claimed", "running", "resuming", "suspended", *BITIS}
AYRINTI = {"working", "waiting_for_user", "waiting_for_approval", "finished", "inactivity", "user_request", "error", *pilot.KOTA}
KILIT = threading.Lock()
SURUYOR, DENEME, SONUC = set(), {}, {}  # yalniz surec bellegi: oturumlar, oturum basina deneme, gorev basina sonuc


def kurulus():
    return os.environ.get("DEVIN_ORG_ID", "")


def onekli(sid):
    return sid if sid.startswith("devin-") else "devin-" + sid


def istek(method, sid, sure=SOKET):
    """(HTTP kodu, govde). (None, None): yanit yok, yarim, bozuk ya da siniri asti. DELETE govdesi okunmaz."""
    if method not in ("GET", "DELETE"):
        raise ValueError("method")
    if not pilot.SESSION.fullmatch(sid):
        raise ValueError("session")
    key = os.environ.get("DEVIN_API_KEY")
    if not re.fullmatch(r"org-[a-f0-9]{32}", kurulus()) or not key:
        raise PermissionError("api_unavailable")
    conn = http.client.HTTPSConnection("api.devin.ai", timeout=max(1, min(SOKET, sure)))
    try:
        conn.request(method, f"/v3/organizations/{kurulus()}/sessions/{onekli(sid)}", None, {"Authorization": "Bearer " + key})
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


def isle(card, data):
    """Karti mevcut evaluate yolu yazar. Esitleme acikken yerel yazim yok, bulut bir kez tetiklenir."""
    if card["verification"] != "pending":
        return
    with suppress(Exception):  # izleyici once yazmis ya da gunluk okunamiyor olabilir; gorunum guncel karttan turer
        if sync.enabled():
            sync.dispatch()
        else:
            pilot.evaluate(dict(card), dict(data, session_id=card["session_id"]))


def sozcuk(deger, bilinen):
    return "yok" if deger is None else deger if isinstance(deger, str) and deger in bilinen else "taninmadi"


def yaz(metin):
    with suppress(Exception):
        print("pilot durdur" + metin, file=sys.stderr, flush=True)


def uygula(card, saat=time.monotonic, bekle=time.sleep):
    """En cok bir DELETE. Sonuc yalniz GET'ten okunur; `gonderildi` ve `bitti` sonraki denemelerde korunur."""
    task, sid, son_an = card["task_id"], card["session_id"], saat() + SURE
    anlar = [calendar.timegm(time.strptime(e.ts, "%Y-%m-%dT%H:%M:%SZ")) for e in pilot.events() if e.task_id == task][:2]
    with KILIT:
        s = SONUC[task] = dict(SONUC.get(task) or dict(gonderildi=False, bitti=False, cikti=False))
        s["durum"] = "belirsiz" if s["gonderildi"] else "ulasilamadi"
    olcum, data = dict.fromkeys(("del", "get", "zaman")), {}

    def oku():
        olcum["get"], yanit = istek("GET", sid, son_an - saat())
        return yanit

    try:
        ilk = oku()
        if ilk is None:
            s["durum"] = {401: "yetki_yok", 403: "yetki_yok", 404: "bulunamadi"}.get(olcum["get"], s["durum"])
            return
        data = ilk
        olcum["zaman"] = zaman(data.get("created_at"), anlar[0], anlar[-1])
        if not bizim(card, data) or olcum["zaman"] not in ("sn", "ms"):
            s["durum"] = "kimlik_uyusmuyor"
            return
        s["bitti"], s["cikti"] = data.get("status") in BITIS, sonuc_var(card, data)
        if s["bitti"] or s["cikti"]:
            s["durum"] = "sonuc_hazir" if s["cikti"] else "durduruldu" if s["gonderildi"] else "zaten_bitmis"
            return isle(card, data)
        if son_an - saat() < SOKET:
            return
        s["gonderildi"], s["durum"] = True, "belirsiz"
        sil = olcum["del"] = istek("DELETE", sid, son_an - saat())[0]
        if sil in (401, 403):
            s["durum"] = "yetki_yok"
            return
        if sil is not None and 200 <= sil < 300:
            s["durum"] = "istek_kabul"
        for tur in range(KONTROL):
            if tur:
                bekle(ARA)
            if saat() >= son_an:
                break
            yeni = oku()
            if yeni is not None and bizim(card, yeni):
                data = yeni
                s["bitti"], s["cikti"] = data.get("status") in BITIS, sonuc_var(card, data)
                if s["bitti"]:
                    s["durum"] = "durduruldu"
                    break
        if s["bitti"] or s["cikti"]:
            isle(card, data)
    except PermissionError:
        s["durum"] = "ayar_eksik"
    except Exception:
        pass  # durum son bilinen haliyle kalir; DELETE denendiyse `gonderildi` bunu soyler
    finally:
        yaz(" olcum: del=%s get=%s durum=%s ayrinti=%s zaman=%s" % (
            olcum["del"] or "yok", olcum["get"] or "yok", sozcuk(data.get("status"), DURUMLAR),
            sozcuk(data.get("status_detail"), AYRINTI), olcum["zaman"] or "yok"))


def gorunum(card):
    """Ekran degeri her okumada guncel karttan turer. Durdurma yoksa None. Kapanmis kart verilmez."""
    with KILIT:
        s, surer = dict(SONUC.get(card["task_id"]) or {}), card["session_id"] in SURUYOR
    karar = card["verification"]
    if not (s or surer):
        return None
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
    return dict(durum=durum, adim=adim, gonderildi=bool(s.get("gonderildi")), bitti=bitti, cikti=bool(s.get("cikti")))


def alanlar(card):
    """/pilot yanitina eklenir; durdurma yoksa bos. stop_review: bu gorevin incelemesi durdurulmustu."""
    if not card or card.get("closure"):
        return {}
    stop, inceleme = gorunum(card), SONUC.get(review.kimlik(card["task_id"])) or {}
    return dict({"stop": stop} if stop else {}, **({"stop_review": True} if inceleme.get("gonderildi") else {}))


def engel(body):
    """Kapanis kapisi: durdurma surerken her zaman, bitisi gorulmeyen durdurmada operator beyani yoksa kapali."""
    with KILIT:
        s = SONUC.get(body["task_id"]) or {}
        return body["provider_session_id"] in SURUYOR or bool(
            s.get("gonderildi") and not s["bitti"] and "bitis" not in body)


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
    yaz(": %s %s" % (task, stop["durum"]))
    return 200, {"kind": "pilot", "exit": int(card["state"] == "ON_HOLD"), "card": card, "stop": stop}
