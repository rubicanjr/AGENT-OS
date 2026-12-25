"""D-255: karttaki "Calisma durumu" satirlari. izle yalniz bellek tutar, satirlar pilot gunlugunu kilitsiz salt okur; ag ve yazma yok."""
import calendar
import json
import threading
import time
from hashlib import sha256

import office_pilot as pilot
import office_pilot_sync as sync

GECIKTI, DURDU, UZUN, TAVAN = 120, 420, 3600, 64  # sn, sn, sn, oturum; ilk ucu tasarim degeri, olcum degil
ACILIS = time.monotonic()
KILIT = threading.Lock()
KAYIT = {}  # oturum -> bas, deneme, basari (monotonic), hata (sinif), durum (kapali listeden metin)
ACIK = {"new": "Görev açılıyor", "claimed": "Görev açılıyor", "running": "Görev çalışıyor", "resuming": "Görev sürdürülüyor"}
YANIT = "Oturum yanıt verdi, sonuç işleniyor"
HATA = {
    "ag": "Sağlayıcıya ulaşılamıyor; ofis kendisi yeniden dener",
    "red": "Sağlayıcı isteği reddetti; ofis kendisi yeniden dener",
    "yetki": "Anahtarın yetkisi yok; anahtarı denetleyin. Ofis 5 dk arayla yeniden dener, 24 saat sonra durur; anahtarı değiştirdiyseniz OFIS_KAPAT, sonra OFIS_AC",  # servis anahtari yalniz acilista alir
    "yok": "Oturum sağlayıcıda bulunamadı; ofis kendisi yeniden dener",
    "hiz": "Sağlayıcının istek sınırı aşıldı; ofis bekleyip yeniden dener",
    "bozuk": "Sağlayıcının yanıtı okunamadı; ofis kendisi yeniden dener",
    "ayar": "Sağlayıcı ayarı eksik; ayarı düzeltin, OFIS_KAPAT, sonra OFIS_AC",
}
NEDEN = {
    "operator_review": "Sonuç hazır; kararınız bekleniyor",
    "verified": "Teslim edilen satırlar doğrulandı",
    "builder_stopped": "Çalışma durdu, sonuç karta alınamadı",
    "result_unavailable": "Sonuç alınamadı",
    "result_timeout": "Sonuç süresinde gelmedi",
    "session_mismatch": "Sağlayıcı kaydı kartla uyuşmuyor",
    "submission_uncertain": "Gönderimin sonucu belirsiz; oturum açılmış olabilir",
    "missing_session": "Geçerli oturum kimliği gelmedi; oturum açılmış olabilir",
    "access_denied": "Gönderim izin hatasıyla kesildi; oturum açılmış olabilir",
    "api_unavailable": "Gönderilmedi: anahtar veya kuruluş ayarı eksik",
    "quota_unconfirmed": "Gönderilmedi: kota onayı ayarı eksik",
    "pin_mismatch": "Sonuç başka bir kaynak sürümden geldi",
    "source_blob_mismatch": "Teslim doğrulanamadı: kaynak dosya farklı",
    "task_or_sha_mismatch": "Teslim doğrulanamadı: görev veya kaynak SHA farklı",
    "file_count": "Teslim doğrulanamadı: dosya sayısı farklı",
    "invalid_row": "Teslim doğrulanamadı: satır biçimi bozuk",
    "unknown_or_duplicate_path": "Teslim doğrulanamadı: dosya yolu bilinmiyor veya yineleniyor",
    "source_line_mismatch": "Teslim doğrulanamadı: kaynak satırı farklı",
    "document_line_mismatch": "Teslim doğrulanamadı: belge satırı farklı",
    "closed_accepted": "Kabul edildi; kart kapalı",
    "closed_rejected": "Reddedildi; kart kapalı",
    "closed_terminated": "Oturum sonlandı kaydıyla kapatıldı",
    "closed_not_created": "Oturum oluşmadı kaydıyla kapatıldı",
}


def _yaz(sid, an, **alan):
    """an: saat() degerinin yazilacagi alanlar. Kendi hatasi okumayi etkilemez."""
    try:
        with KILIT:
            if sid not in KAYIT and len(KAYIT) >= TAVAN:
                del KAYIT[next(iter(KAYIT))]
            KAYIT.setdefault(sid, {}).update(dict.fromkeys(an, time.monotonic()), **alan)
    except Exception:
        pass


def _durum(data):
    try:
        return ACIK.get(data["status"], YANIT) if data.get("status_detail") in (None, "working") else YANIT
    except Exception:
        return YANIT


def izle(sid, fetch, sinif):
    """Ayni okuma islevi; sonuc ve istisna nesnesi degismeden gecer."""
    _yaz(sid, ("bas",))

    def oku(session):
        _yaz(sid, ("deneme",))
        try:
            data = fetch(session=session)
        except Exception as exc:
            try:
                hata = sinif(exc) or "ag"
            except Exception:
                hata = "ag"
            _yaz(sid, (), hata=hata)
            raise
        _yaz(sid, ("basari",), hata=None, durum=_durum(data))
        return data
    return oku


def _sure(sn):
    sn = int(sn)
    if sn < 60:
        return f"{sn} sn"
    return f"{sn // 60} dk" if sn < 3600 else f"{sn // 3600} sa {sn % 3600 // 60} dk"


def _zamanlar(card, target):
    """(ilk satir, sonuc satiri ya da None, bagli satir) epoch sn; satir baga kadar okunur, bag bulunamazsa None."""
    task, ilk, sonuc = card["task_id"], None, None
    for ham in pilot.journal().read_bytes().splitlines(True):
        if task.encode() not in ham:
            continue
        e = json.loads(ham)
        if e["task_id"] != task:
            continue
        an = calendar.timegm(time.strptime(e["ts"], "%Y-%m-%dT%H:%M:%SZ"))
        ilk = an if ilk is None else ilk
        if sonuc is None and json.loads(e["detail"])["verification"] != "pending":
            sonuc = an
        if sha256(ham[:-1]).hexdigest() == target["event_sha256"]:
            return ilk, sonuc, an
    return None


def _okuma(card, kart_yasi, stop):
    """IN_PROGRESS kartin iki satiri. Sessizlik en yeni olaydan sayilir."""
    with KILIT:
        k = dict(KAYIT.get(card["session_id"]) or {})
    simdi, basari, hata = time.monotonic(), k.get("basari"), k.get("hata")
    yaslar = [simdi - an for an in (ACILIS, k.get("bas"), k.get("deneme")) if an is not None]
    if "deneme" not in k and kart_yasi is not None:
        yaslar.append(kart_yasi)
    sessiz = min(yaslar)
    metin = HATA[hata] if hata else k.get("durum") or "İlk okuma bekleniyor"
    if stop and stop.get("durum") == "suruyor":
        metin = "Durdurma sürüyor; ofisi kapatmayın"  # D-254: kapatmak DELETE sonucunu kaybettirir
    elif sessiz > DURDU and stop and (stop.get("gonderildi") or stop.get("bitti")):
        metin = "Okuma durdu; önce Durdurma satırına bakın"  # durdurma sonucu yalniz bellekte; kapatma onerilmez
    elif sessiz > DURDU:
        metin = "Okuma durdu; OFIS_KAPAT, sonra OFIS_AC"
    elif sessiz > GECIKTI and hata not in ("yetki", "hiz"):
        metin = "Okuma gecikti; ofis kendisi yeniden dener"
    elif stop and (stop.get("gonderildi") or stop.get("bitti")) and not hata:
        metin = "Durdurma satırına bakın"  # okuma durdurmadan eski olabilir; "calisiyor" denmez
    return ["Son başarılı okuma  " + ("henüz yok" if basari is None else _sure(max(0, simdi - basari)) + " önce"),
            "Durum  " + metin]


def satirlar(card, target, stop=None):
    """En cok 4 sabit satir; istisna yukseltmez. Saglayici degeri, kimlik ve hata metni hicbir satira girmez."""
    try:
        bekliyor = card["verification"] == "pending"
        if bekliyor and card["state"] == "IN_PROGRESS" and sync.enabled():
            return ["Durum  Bulutta; bu bilgisayardan izlenemez"]
        sure = yas = None
        try:
            ilk, sonuc, son = _zamanlar(card, target)
            simdi = time.time()
            sure, yas = (simdi if bekliyor else sonuc) - ilk, simdi - son
        except Exception:
            pass
        if sure is None or sure < 0:
            sure, yas = None, None
        sonraki = ["Süre  " + ("bilinmiyor" if sure is None else _sure(sure))]
        if not bekliyor:
            return sonraki + ["Durum  " + NEDEN.get(card["verification"], "Bilinmeyen durum")]
        sonraki += _okuma(card, yas, stop) if card["state"] == "IN_PROGRESS" else ["Durum  Gönderim sonucu bekleniyor"]
        return sonraki + (["Beklenenden uzun sürüyor; sağlayıcı ekranına bakın"] if (sure or 0) > UZUN else [])
    except Exception:
        return ["Çalışma durumu okunamadı"]
