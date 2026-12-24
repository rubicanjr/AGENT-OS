"""D-258: yarim kalan rezervasyon (.claim) ya da tam kapanis makbuzu yuzunden kilitlenen pilotu, eksik gunluk
kaydini TAMAMLAYARAK acar. Varsayilan yalniz teshis. Dosya silmez/tasimaz, ag kullanmaz, gorev gondermez.

  python tools/office_pilot_kilit.py                      teshis (hicbir sey yazmaz)
  python tools/office_pilot_kilit.py --kurtar <ONAY SHA>  yalniz teshiste gosterilen durum degismediyse yazar
Cikis: 0 kilit yok / tamamlandi, 1 kurtarilabilir, 3 reddedildi, 2 kullanim."""
import calendar
import io
import json
import os
import re
import subprocess
import sys
import time
from contextlib import contextmanager
from hashlib import sha256
from types import SimpleNamespace

import office_control as control
import office_pilot as pilot
import office_pilot_review as review
import office_pilot_sync as sync
import office_stream as stream

SORU_YOK = sha256(b"D-258:soru-metni-bilinmiyor").hexdigest()
CLAIM = re.compile(rb"([0-9a-f]{0,39}|[0-9a-f]{40}\r?\n?)")
RET = {
    "pilot_ayari_yok": "Pilot gunlugu secili degil (agentos.pilot).",
    "gunluk_yok": "Gunluk dosyasi yok; bos gunluk olusturulmadi.",
    "esitleme_acik": "Bulut esitlemesi acik; uzak kayit okunmadan yerel satir eklenmez (D-253).",
    "yarim_satir": "Gunlugun son satiri yarim. Bu arac yarim satiri DUZELTMEZ; satir oturum kimligi tasiyor olabilir.",
    "okunamadi": "Gunluk, rezervasyon ya da makbuz guvenli okunamadi (izin, bag ya da dosya hatasi).",
    "gunluk_bozuk": "Kilit yarim kayittan degil; gunluk ya da makbuzlar baska nedenle tutarsiz.",
    "birden_fazla": "Birden cok sahipsiz kayit var; gunlukten satir eksilmis olabilir.",
    "claim_adi": "Rezervasyon dosyasinin adi taninmiyor.",
    "claim_icerigi": "Rezervasyon icerigi yarim bir kaynak SHA degil.",
    "claim_eski": "Rezervasyon son gunluk satirindan eski; gunlukten satir eksilmis olabilir.",
    "acik_kart": "Baska bir kart acikken rezervasyon olusmaz; gunlukten satir eksilmis olabilir.",
    "inceleme_bagi": "Inceleme kaydinin ana karti yok ya da kaynak SHA'si farkli.",
    "makbuz_yarim": "Kapanis makbuzu yarim; hangi karar verildigi okunamiyor.",
    "sonuc_dogrulanamadi": "Onerilen kayit gunluk denetiminden gecmedi.",
    "onay_eski": "Onay bu duruma ait degil; durum degismis. Teshisi yeniden calistirin.",
    "iz_yazilamadi": "Iz kaydi yazilamadi; gunluge ve rezervasyona dokunulmadi.",
    "yarida_kaldi": "Yazim yarida kaldi. Teshisi yeniden calistirin.",
}


class Red(Exception):
    pass


def kosul(ok, kod):
    if not ok:
        raise Red(kod)


def gunluk_sec():
    """OFIS_AC ile ayni ayar; ofis_servis.pilot_stream'in tersine eksik dizin ya da dosya OLUSTURMAZ."""
    if os.environ.get(stream.ENV):
        return
    try:
        out = subprocess.run(["git", "config", "--local", "--get", "agentos.pilot"],
                             capture_output=True, text=True, timeout=10, cwd=stream.ROOT)
    except (OSError, subprocess.SubprocessError):
        raise Red("pilot_ayari_yok")
    deger = out.stdout.strip()
    kosul(out.returncode == 0 and re.fullmatch(r"\.d209-[a-z0-9_-]+", deger), "pilot_ayari_yok")
    os.environ[stream.ENV] = os.path.join(str(stream.ROOT), deger, "pilot.jsonl")


@contextmanager
def kilit():
    """pilot.locked ile ayni kilitler; scan kilitli pilotta gecmedigi icin burada kosulmaz."""
    with pilot.LOCK:
        try:
            path = pilot.journal()
            var = path.exists()
        except pilot.ERRORS:
            raise Red("gunluk_yok")
        kosul(var, "gunluk_yok")
        try:
            pilot.regular(path)
            handle = path.open("r+b")
        except pilot.ERRORS:
            raise Red("okunamadi")
        with handle:
            try:
                pilot.lock_file(handle)
                pilot.require(os.path.samestat(os.fstat(handle.fileno()), path.stat()))
            except pilot.ERRORS:
                raise Red("okunamadi")
            yield path, handle


def tara(raw, claimler, jid, makbuzlar):
    """Gercek scan'i bellekteki gunluk ve rezervasyonlarla kosar; diske yazmaz. claimler: {ad: (yol, icerik)}."""
    dosyalar = [SimpleNamespace(name=ad, lstat=yol.lstat, read_bytes=lambda b=b: b) for ad, (yol, b) in claimler.items()]
    return pilot.scan(io.BytesIO(raw), SimpleNamespace(parent=SimpleNamespace(iterdir=lambda: dosyalar)), jid, makbuzlar)


def ekle(raw, kart, rol):
    detay = json.dumps(kart, ensure_ascii=False)
    satir = dict(seq=raw.count(b"\n") + 1, ts=stream._now(), decision_id=pilot.DECISION, task_id=kart["task_id"], role=rol,
                 action=stream.TRANS + kart["state"], status="OK", detail=detay, evidence_sha256=stream.sha16(detay))
    return raw + (json.dumps(satir, ensure_ascii=False) + "\n").encode("utf8")


def rezervasyon(ad, yol, icerik, raw, cards, window, jid):
    """(gorev, eklenecek rezervasyon baytlari, kayitlar, notlar)"""
    task = ad[:-len(".claim")]
    genel = pilot.TASK_GEN.fullmatch(task)
    kosul(ad == task + ".claim" and (genel or pilot.TASK.fullmatch(task)), "claim_adi")
    kosul(CLAIM.fullmatch(icerik), "claim_icerigi")
    kosul(not window[2], "acik_kart")
    satirlar = raw.splitlines()
    if satirlar:
        son = calendar.timegm(time.strptime(json.loads(satirlar[-1])["ts"], "%Y-%m-%dT%H:%M:%SZ"))
        kosul(yol.lstat().st_mtime >= son - 2, "claim_eski")
    bilinen, notlar = icerik[:40].decode("ascii"), []
    sha, sunucu = bilinen + "0" * (40 - len(bilinen)), pilot.GENEL_SERIT
    if task.startswith(pilot.INCELEME_ONEK):
        ana = cards.get("GEN-" + task[len(pilot.INCELEME_ONEK):])
        kosul(ana and "summary_sha256" in ana and ana["source_sha"].startswith(bilinen), "inceleme_bagi")
        sha, rapor = ana["source_sha"], review.bag(ana)
    elif genel:
        try:
            metin = pilot.metin_yolu(jid, task)
            pilot.regular(metin)
            rapor = sha256(json.loads(metin.read_text(encoding="ascii")).encode("utf8")).hexdigest()
        except pilot.ERRORS:
            rapor = SORU_YOK
            notlar.append("Soru metni bulunamadi; kartta sabit 'bilinmiyor' ozeti yer alir.")
    else:
        rapor, sunucu = pilot.evidence.REPORT, pilot.evidence.SERVER
    if len(bilinen) < 40 and not task.startswith(pilot.INCELEME_ONEK):
        notlar.append("Kaynak SHA yarim (%d/40); eksik haneler 0 ile doldurulur, gercek SHA DEGILDIR." % len(bilinen))
    tam = (sha + "\n").encode("ascii")
    eksik = b"" if icerik in (tam, tam[:-1] + b"\r\n") else b"\n" if len(icerik) > 40 else tam[len(icerik):]
    kart = dict(task_id=task, source_sha=sha, session_id=None, files=[], report=rapor, server=sunucu)
    return task, eksik, [(dict(kart, state="SCHEDULED", verification="pending"), "SYSTEM"),
                         (dict(kart, state="ON_HOLD", verification="submission_uncertain"), "SYSTEM")], notlar


def makbuz(icerik, ad, cards):
    try:
        veri = json.loads(icerik.decode("ascii"), object_pairs_hook=pilot.unique)
        pilot.require(pilot.canonical(veri) == icerik and pilot.receipt(veri) == ad)
        task, sonuc = veri["task_id"], veri["outcome"]
    except pilot.ERRORS:
        raise Red("makbuz_yarim")
    kosul(task in cards, "sonuc_dogrulanamadi")
    durum = {"accepted": "DONE", "rejected": "ON_HOLD"}.get(sonuc, cards[task]["state"])
    kart = dict(cards[task], closure=veri, verification="closed_" + str(sonuc), state=durum)
    return task, [(kart, "COMMITTER")], ["Karar makbuzdan aynen alinir: " + str(sonuc)]


def teshis(path, handle):
    """Kilit yoksa None; kurtarilabilirse plan; aksi halde Red. Kilit altinda cagrilir, yazmaz."""
    kosul(not sync.enabled(), "esitleme_acik")
    try:
        handle.seek(0)
        raw, jid = handle.read(), pilot.journal_id()
        kosul(not raw or raw.endswith(b"\n"), "yarim_satir")
        makbuzlar = pilot.receipts(jid)
        claimler = {}
        for p in path.parent.iterdir():
            if p.name.lower().endswith(".claim"):
                pilot.regular(p)
                claimler[p.name] = (p, p.read_bytes())
    except pilot.ERRORS:
        raise Red("okunamadi")
    try:
        tara(raw, claimler, jid, dict(makbuzlar))
        return None
    except pilot.ERRORS:
        pass
    try:
        gorevler = {json.loads(s)["task_id"] + ".claim" for s in raw.splitlines()}
    except pilot.ERRORS:
        raise Red("gunluk_bozuk")
    sahipsiz, kalan = sorted(set(claimler) - gorevler), dict(makbuzlar)
    bagli = {ad: v for ad, v in claimler.items() if ad not in sahipsiz}
    try:
        cards, _, window = tara(raw, bagli, jid, kalan)
        kalan = {}
    except pilot.ERRORS:
        try:
            cards, _, window = tara(raw, bagli, jid, {ad: b for ad, b in makbuzlar.items() if ad not in kalan})
        except pilot.ERRORS:
            raise Red("gunluk_bozuk")
    kosul(len(sahipsiz) + len(kalan) == 1, "birden_fazla" if sahipsiz or kalan else "gunluk_bozuk")
    eksik, yeni = b"", dict(claimler)
    try:
        if sahipsiz:
            ad = sahipsiz[0]
            tur = "rezervasyon"
            task, eksik, kayitlar, notlar = rezervasyon(ad, *claimler[ad], raw, cards, window, jid)
            yeni[ad] = (claimler[ad][0], claimler[ad][1] + eksik)
        else:
            tur, (ad, icerik) = "makbuz", next(iter(kalan.items()))
            task, kayitlar, notlar = makbuz(icerik, ad, cards)
    except pilot.ERRORS:
        raise Red("okunamadi")
    try:
        sonra = raw
        for kart, rol in kayitlar:
            sonra = ekle(sonra, kart, rol)
        pilot.require(tara(sonra, yeni, jid, dict(makbuzlar))[0][task] == kayitlar[-1][0])
    except pilot.ERRORS:
        raise Red("sonuc_dogrulanamadi")
    ozet = lambda b: sha256(b).hexdigest()
    onay = ozet(json.dumps([1, tur, jid, ad, ozet(raw), {a: ozet(b) for a, (_, b) in claimler.items()},
                            {a: ozet(b) for a, b in makbuzlar.items()}, eksik.decode("ascii"), kayitlar], sort_keys=True).encode())
    return dict(tur=tur, gorev=task, jid=jid, dosya=ad, claim=claimler.get(ad), eksik=eksik, kayitlar=kayitlar,
                notlar=notlar, onay=onay, gunluk=ozet(raw))


def iz_yaz(plan):
    """Degisiklikten ONCE: ozel dizinde eski durum ve onerilen kayit. Soru metni ve anahtar yazilmaz."""
    kok = control.token_dir() / "pilot-kurtarma"
    yol = kok / plan["jid"] / ("%s-%d.json" % (plan["gorev"], time.time_ns()))
    eski = plan["claim"][1].decode("ascii") if plan["claim"] else None
    veri = json.dumps(dict(v=1, zaman=stream._now(), onay=plan["onay"], tur=plan["tur"], gorev=plan["gorev"], dosya=plan["dosya"],
                           gunluk_sha256=plan["gunluk"], eski_claim=eski, claim_eki=plan["eksik"].decode("ascii"),
                           durumlar=[k["state"] + "/" + k["verification"] for k, _ in plan["kayitlar"]]))
    try:
        for dizin in (kok, yol.parent):
            if not dizin.exists():
                dizin.mkdir(mode=0o700)
                if control._is_nt():
                    control.protect_directory(dizin)
            control.private_path(dizin, dizin.lstat(), 0o700)
        if control._is_nt():
            pilot.require(control._win_acl_write(str(yol), veri, owner=True))
        else:
            with os.fdopen(os.open(yol, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="ascii") as out:
                out.write(veri)
                out.flush()
                os.fsync(out.fileno())
    except pilot.ERRORS:
        raise Red("iz_yazilamadi")


def claim_tamamla(plan):
    """Yalniz sona ekler: var olan baytlar degismez. Yarida kalirsa icerik yine gecerli bir yarim SHA'dir."""
    yol, eski = plan["claim"]
    with yol.open("r+b") as out:
        pilot.require(os.path.samestat(os.fstat(out.fileno()), yol.lstat()) and out.read() == eski)
        out.write(plan["eksik"])
        out.flush()
        os.fsync(out.fileno())


def kurtar(onay):
    with kilit() as (path, handle):
        plan = teshis(path, handle)
        if plan is None:
            return None
        kosul(onay == plan["onay"], "onay_eski")
        iz_yaz(plan)
        try:
            if plan["eksik"]:
                claim_tamamla(plan)
            for kart, rol in plan["kayitlar"]:
                pilot.append_card(handle, kart, rol)
        except pilot.ERRORS:
            raise Red("yarida_kaldi")
        return plan


def goster(plan):
    kart = plan["kayitlar"][-1][0]
    print("KILITLI · %s · %s" % (plan["tur"], plan["gorev"]))
    print("Dosya: " + plan["dosya"])
    print("Kaynak SHA: " + kart["source_sha"])
    if plan["eksik"]:
        print("Rezervasyonun sonuna eklenecek bayt: %d" % len(plan["eksik"]))
    for k, rol in plan["kayitlar"]:
        print("Eklenecek kayit: %s/%s (%s)" % (k["state"], k["verification"], rol))
    for satir in plan["notlar"]:
        print("Not: " + satir)
    if plan["tur"] == "rezervasyon":
        print("DIKKAT: Saglayicida oturum acilmis OLABILIR. Kapatmadan once saglayici ekraninda gorev kimligini arayin.")
    print("ONAY SHA: " + plan["onay"])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and (len(argv) != 2 or argv[0] != "--kurtar" or not re.fullmatch("[0-9a-f]{64}", argv[1])):
        print(__doc__)
        return 2
    try:
        gunluk_sec()
        if argv:
            plan = kurtar(argv[1])
            if plan:
                print("TAMAMLANDI · %s · %s" % (plan["gorev"], plan["kayitlar"][-1][0]["verification"]))
                return 0
        else:
            with kilit() as (path, handle):
                plan = teshis(path, handle)
            if plan:
                goster(plan)
                return 1
        print("KILIT YOK · hicbir sey yazilmadi")
        return 0
    except Red as exc:
        print("REDDEDILDI · %s · %s" % (exc, RET[str(exc)]))
        return 3


if __name__ == "__main__":
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(errors="backslashreplace")
    raise SystemExit(main())
