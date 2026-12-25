"""D-252: bekleyen pilot kartlarini ayni oturumdan toplar. Saglayiciya yalniz session= ile okuma yapar."""
import http.client
import sys
import threading
import time
from contextlib import suppress

import office_pilot as pilot
import office_pilot_sync as sync

TUR, SESSIZ, UZUN, YINELE = 300, 90, 3600, 86400
YEREL = 10
# sinif: (ardisik tavan, bekleme sn). hiz siniri tavansizdir; beklemesi 60'tan 300'e katlanir.
SINIR = {"yetki": (288, 300), "yok": (60, 30), "red": (360, 0), "bozuk": (10, 30)}
KOD = {401: "yetki", 403: "yetki", 404: "yok", 429: "hiz"}
KILIT = threading.Lock()
IZLENEN, UYARI = set(), {}


def yaz(task, durum, an=None):
    """Surec basina bir kez; `an` verilirse 24 saatte bir yinelenir (tavansiz beklemeler). Yazim hatasi izlemeyi durdurmaz."""
    with KILIT:
        son = UYARI.get((task, durum))
        if son is not None and (an is None or an - son < YINELE):
            return
        UYARI[task, durum] = an or 0
    with suppress(Exception):
        print(f"pilot kurtarma: {task} {durum}", file=sys.stderr, flush=True)


def sinif(exc):
    """Hatanin sinifi; None: ag hatasi, sayilmaz."""
    if isinstance(exc, PermissionError):
        return "ayar" if str(exc) in ("api_unavailable", "quota_unconfirmed") else None
    if isinstance(exc, OSError):
        return KOD.get(getattr(exc, "kod", None), "red") if str(exc) == "api_error" else None
    return None if isinstance(exc, http.client.HTTPException) else "bozuk"


def _izlenen(sid, fetch):
    """D-255: okuma zamanini bellege not eder. Yuklenemezse ham fetch doner; toplama durmaz."""
    try:
        import office_pilot_durum
        return office_pilot_durum.izle(sid, fetch, sinif)
    except Exception:
        return fetch


def surdur(card, fetch, pause=time.sleep, saat=time.monotonic):
    sid = card.get("session_id")
    if card["verification"] != "pending" or not isinstance(sid, str) or not pilot.SESSION.fullmatch(sid):
        return
    with KILIT:
        if sid in IZLENEN:
            return
        IZLENEN.add(sid)
    try:
        _dongu(dict(card), sid, saat(), _izlenen(sid, fetch), pause, saat)
    finally:
        with KILIT:
            IZLENEN.discard(sid)


def _bitis_notu(card, data):
    """Yalniz uyari: karar evaluate'indir. Buradaki hata sonucu etkilemez."""
    try:
        son = pilot.card_for(card["task_id"])["verification"]
        if son == "builder_stopped" and pilot.cikti_gecerli(card, data.get("structured_output")):
            yaz(card["task_id"], "cikti_kartta_degil, saglayici ekranindan okuyun")
        elif son in ("operator_review", "verified") and pilot.erken_bitti(data.get("status"), data.get("status_detail")):
            yaz(card["task_id"], "oturum_erken_bitmis_olabilir, sonucu dikkatle inceleyin")
    except Exception:
        pass


def _dongu(card, sid, ilk, fetch, pause, saat):
    task, tur, yerel, hiz, say = card["task_id"], 0, 0, 0, dict.fromkeys(SINIR, 0)
    while True:
        ara, tur, tur_sinifi, bak = (5 if tur < 120 else 30), tur + 1, None, False
        if saat() - ilk >= UZUN:
            yaz(task, "uzun_suruyor, saglayici ekranina bakin", saat())
        try:
            data = fetch(session=sid)
        except Exception as exc:
            tur_sinifi = sinif(exc)
        else:
            say.update(yetki=0, yok=0, red=0)
            hiz = 0
            try:
                if pilot.evaluate(dict(card), data):
                    return _bitis_notu(card, data)
                say["bozuk"] = yerel = 0
            except Exception:
                tur_sinifi, bak = "bozuk", True
        if tur_sinifi == "hiz":
            ara, hiz = min(300, 60 << min(hiz, 3)), hiz + 1
            yaz(task, "hiz_siniri, bekleniyor", saat())
        elif tur_sinifi == "ayar":
            ara = 30
            yaz(task, "ayar_eksik", saat())
        elif tur_sinifi:
            say[tur_sinifi] += 1
            ara = max(ara, SINIR[tur_sinifi][1])
            if tur_sinifi == "yetki":
                yaz(task, "yetki_yok, anahtari denetleyin")
            if say[tur_sinifi] >= SINIR[tur_sinifi][0]:
                try:
                    pilot.record(dict(card), "ON_HOLD", "result_unavailable")
                    return
                except Exception:
                    bak = True
        if bak:
            try:
                yeni = pilot.card_for(task)
            except Exception:
                say["bozuk"], yerel = max(0, say["bozuk"] - 1), yerel + 1
                if yerel >= YEREL:
                    return yaz(task, "yerel_hata, sonraki taramada denenecek")
            else:
                yerel = 0
                if not yeni or yeni["verification"] != "pending":
                    return
        pause(ara)


def tara(fetch, gorulen, saat):
    with pilot.locked() as (_, (cards, _, _)):
        bekleyen = [dict(c) for c in cards.values() if c["verification"] == "pending"]
    for card in bekleyen:
        task = card["task_id"]
        try:
            if card["state"] == "SCHEDULED":
                if saat() - gorulen.setdefault(task, saat()) >= SESSIZ:
                    pilot.record(card, "ON_HOLD", "submission_uncertain")
                    yaz(task, "belirsiz, saglayici kaydina bakin")
            elif not sync.enabled() and card["session_id"] not in IZLENEN:
                threading.Thread(target=surdur, args=(card, fetch), daemon=True).start()
                yaz(task, "surduruluyor")
        except Exception:
            yaz(task, "yerel_hata, sonraki taramada denenecek")
    return bekleyen


def _imza():
    try:
        s = pilot.journal().stat()
        return s.st_size, s.st_mtime_ns
    except FileNotFoundError:
        return 0, 0


def bekci(fetch, pause=time.sleep, saat=time.monotonic):
    gorulen, temiz = {}, None
    while True:
        ara = TUR
        try:
            imza = _imza() if pilot.available() else temiz
            if imza != temiz:
                bekleyen = tara(fetch, gorulen, saat)
                temiz = None if bekleyen else imza
                if any(c["state"] == "SCHEDULED" for c in bekleyen):
                    ara = SESSIZ
        except Exception:
            temiz = None
            yaz("gunluk", "okunamadi")
        pause(ara)


def baslat(fetch=None):
    try:
        threading.Thread(target=bekci, args=(fetch or pilot.api,), daemon=True).start()
    except RuntimeError:
        yaz("bekci", "baslatilamadi")
