"""D-252 kurtarma sozlesme testleri (R1-R24). Offline: saglayici sahte, bekleme sanal saatle; gercek oturum yok."""
import contextlib, http.client, io, os, re, secrets, ssl, subprocess, sys, tarfile, tempfile, threading, time, unittest
import multiprocessing as mp
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import office_control as control
import office_pairing
import office_pilot as pilot
import office_pilot_cloud as cloud
import office_pilot_kurtarma as kurtarma
import office_pilot_review as review
import office_stream as stream
import test_office_pilot as ortak  # yalniz yardimcilar: sample, intent, close_body

SHA, SORU = "a" * 40, "gizli soru metni"
SID, SID_R, SID_2 = ("devin-" + n * 32 for n in "347")
CIKTI = dict(summary="gizli ozet", files_changed=0, head_sha=SHA)
TABAN = "289e8493037fa18450e81c632df7e0e53af44d32"  # R15: geri donulecek surum
SURUYOR, BITTI, DOGRU = "IN_PROGRESS/pending", "WAITING_DECISION/operator_review", "WAITING_DECISION/verified"
DURDU, ALINAMADI, BELIRSIZ = ("ON_HOLD/" + v for v in ("builder_stopped", "result_unavailable", "submission_uncertain"))
KOTA = ("usage_limit_exceeded", "out_of_credits", "out_of_quota", "no_quota_allocation", "payment_declined",
        "org_usage_limit_exceeded", "user_usage_limit_exceeded", "total_session_limit_exceeded", "contract_expired")
KOTA_KABUL = True


class Dur(BaseException):
    """Sonsuz donguyu testte keser; urun kodundaki `except Exception` bunu yutmaz."""

def cevap(status="running", detail="finished", cikti=CIKTI):
    return lambda session: dict(status=status, status_detail=detail, session_id=session, structured_output=cikti)

CALISIYOR = cevap("running", "working", None)

def red(kod=None):
    hata = OSError("api_error")
    if kod:
        hata.kod = kod
    return hata

def yaris(kapi, kuyruk, eski):
    """R9 alt sureci: iki surec ayni karti ayni anda okur."""
    sayac, hata = [], None
    def fetch(session=None):
        sayac.append(session)
        kapi.wait(60)
        return cevap()(session)
    try:
        (pilot.collect if eski else kurtarma.surdur)(pilot.card_for("GEN-01"), fetch, lambda sn: None)
    except Exception as exc:
        hata = type(exc).__name__
    kuyruk.put((hata, len(sayac)))

def sunucu(kip):
    """R12 alt sureci: gercek main(), sahte saglayici; TDIR_ENV ve gunluk ust surecten gelir."""
    def saglayici(body=None, session=None):
        print("GET" if body is None else "POST", flush=True)
        if kip == "takili":
            threading.Event().wait(120)
        return cevap()(session)
    def sarmal(session=None):
        print("SARMAL", flush=True)
        return saglayici(session=session)
    http.client.HTTPSConnection = None  # gercek saglayiciya yol yok
    pilot.api, asil = saglayici, kurtarma.baslat
    if kip == "sarmal":
        kurtarma.baslat = lambda: asil(fetch=sarmal)
    return control.main(["--serve", "--port", "0"])


class KurtarmaTests(unittest.TestCase):
    def setUp(self):
        self.stderr = io.StringIO()
        for p in (patch.object(http.client, "HTTPSConnection", side_effect=AssertionError("ag")),
                  patch.object(pilot, "remote_master_sha", return_value=SHA), contextlib.redirect_stderr(self.stderr),
                  patch.dict(os.environ, {"DEVIN_API_KEY": "", "DEVIN_ORG_ID": "", "AGENT_OS_PILOT_QUOTA_ONLY": "",
                                          "AGENT_OS_PILOT_SYNC": ""})):
            p.__enter__()
            self.addCleanup(p.__exit__, None, None, None)
        self.temiz()
    def temiz(self):
        """Bos gunluk, bos surec bellegi, yeni eslestirme; eslestirme deposu da gecici dizindedir (once TDIR_ENV)."""
        gecici, tokens = tempfile.TemporaryDirectory(dir=stream.ROOT, prefix=".d209-"), tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.addCleanup(tokens.cleanup)
        self.root = Path(gecici.name)
        self.path = self.root / "pilot.jsonl"
        os.environ.update({stream.ENV: str(self.path), control.TDIR_ENV: str(Path(tokens.name).resolve())})
        key = secrets.token_urlsafe()
        self.pairing = office_pairing.Pairing(key)
        self.session = self.pairing.redeem(office_pairing.issue(key))
        self.post, self.get, self.saat, self.beklemeler, self.gorulen = 0, 0, 0.0, [], {}
        self.bellek_sil()
    def bellek_sil(self):
        for bellek in (pilot.NONCES, kurtarma.IZLENEN, kurtarma.UYARI, self.gorulen):
            bellek.clear()
        self.stderr.seek(0)
        self.stderr.truncate()
    def gonder(self, task="GEN-01", sid=SID, fetch=None):
        """Gercek gonderim yolu; acilan is parcacigi kosulmaz, cagrisi self.is_ icinde kalir."""
        def saglayici(body=None, session=None):
            if session:
                return cevap()(session)
            self.post += 1
            return dict(session_id=sid)
        fetch = fetch or saglayici
        with patch.object(pilot, "threading") as self.is_:  # genel Thread DEGIL: Windows subprocess kendi okuyucusunu acar
            if task.startswith("GEN-R-"):
                return review.submit("GEN-" + task[6:], fetch)
            if task.startswith("D205-"):
                return pilot.submit(task, fetch)
            return pilot.submit_general(task, SORU, 1, fetch=fetch)
    def yeni(self, task="GEN-01"):
        self.temiz()
        self.gonder(task)
    def ilerle(self, sn):
        self.beklemeler.append(sn)
        self.saat += sn
    def surdur(self, *yanitlar, task="GEN-01", son=None, tavan=10 ** 6):
        """yanitlar: (tekrar, cevap ya da istisna) dizisi, sonra hep `son`. Kartin son hali doner."""
        sira = [y for n, y in yanitlar for _ in range(n)]
        self.get, self.beklemeler = 0, []
        def fetch(session=None):  # body kabul etmez: POST denemesi TypeError olur
            self.get += 1
            y = sira[self.get - 1] if self.get <= len(sira) else (son or cevap())
            if isinstance(y, BaseException):
                raise y
            return y(session)
        def pause(sn):
            self.ilerle(sn)
            if self.get >= tavan:
                raise Dur
        with contextlib.suppress(Dur):
            kurtarma.surdur(pilot.card_for(task), fetch, pause, lambda: self.saat)
        self.assertEqual(kurtarma.IZLENEN, set())  # D-4: her cikis yolunda silinir (Dur dahil)
        return self.karar(task)
    def tara(self, fetch=None):
        """Tek tarama; actigi izleyiciler sirayla ve sanal saatle kosulur."""
        def oku(session=None):
            self.get += 1
            return (fetch or cevap())(session)
        with patch.object(kurtarma, "threading") as t:
            bekleyen = kurtarma.tara(oku, self.gorulen, lambda: self.saat)
        for cagri in t.Thread.call_args_list:
            self.assertIs(cagri[1]["target"], kurtarma.surdur)
            kurtarma.surdur(*cagri[1]["args"], self.ilerle, lambda: self.saat)
        return bekleyen
    def acilis(self, fetch=None):
        """Servis yeniden acildi ve sessiz sure gecti: surec bellegi sifir, iki tarama."""
        self.bellek_sil()
        self.get = 0
        self.tara(fetch)
        self.saat += kurtarma.SESSIZ
        self.tara(fetch)
        return self.karar()
    def karar(self, task="GEN-01"):
        card = pilot.card_for(task)
        return card["state"] + "/" + card["verification"]
    def satir(self):
        return [e.action.split(":")[1] for e in pilot.events()]
    def uyari(self, metin):
        return self.stderr.getvalue().count(metin)
    def yarim(self, task, durum):
        """Gonderim, `durum` satiri yazildiktan sonra dogrulama hatasiyla kesilir (K-12)."""
        asil = pilot.append_card
        def kesik(handle, card, role):
            asil(handle, card, role)
            pilot.require(card["state"] != durum)
        with patch.object(pilot, "append_card", kesik), self.assertRaises(ValueError):
            self.gonder(task)
        self.assertEqual(self.karar(task), durum + "/pending")
    def niyet(self, govde):
        kod, ilk = control.run_intent("pilot", govde, pairing=self.pairing, session=self.session)
        self.assertEqual(kod, 200)
        return control.run_intent("pilot", dict(govde, confirm=True, approval=ilk["approval"]),
                                  pairing=self.pairing, session=self.session)[0]
    def kapat_ve_yeni_gorev(self, task, sonuc, sid=None):
        with patch.object(control.durdur, "istek", ortak.bitmis):  # D-270: kimliksiz kartta yazilan kimlik okunur
            self.assertEqual(self.niyet(ortak.close_body(task, sonuc, sid)), 200)
        self.assertEqual(self.gonder("GEN-YENI", "devin-" + "9" * 32)["state"], "IN_PROGRESS")
    def inceleme_ana(self):
        self.yeni()
        self.assertEqual(self.surdur(), BITTI)
    def d205(self, task):
        return ortak.sample(pilot.evidence.source_sha(), task, self.root / "snapshot")

    def test_r01_scheduled_belirsiz_ve_kapanir(self):
        for sonuc, sid in (("not_created", None), ("terminated", SID)):
            self.temiz()
            self.yarim("GEN-01", "SCHEDULED")
            self.assertEqual((self.acilis(), self.post, self.get), (BELIRSIZ, 0, 0))
            self.assertEqual(self.uyari("GEN-01 belirsiz, saglayici kaydina bakin"), 1)
            with self.assertRaises(pilot.Busy):
                self.gonder("GEN-YENI", SID_2)
            self.kapat_ve_yeni_gorev("GEN-01", sonuc, sid)
    def test_r02_in_progress_ayni_oturumdan(self):
        self.yeni()
        self.assertEqual((self.acilis(), self.get, self.post), (BITTI, 1, 1))
        self.gonder("GEN-R-01", SID_R)
        self.acilis()
        self.assertEqual((self.karar("GEN-R-01"), self.get, self.post), (BITTI, 1, 2))
        teslim = self.d205("D205-KURT")
        self.gonder("D205-KURT", SID_2)
        self.acilis(cevap(cikti=teslim))
        self.assertEqual((self.karar("D205-KURT"), self.get, self.post), (DOGRU, 1, 3))
    def test_r03_basarili_okuma_sayaci_sifirlar(self):
        self.yeni()
        self.assertEqual(self.surdur((359, red()), (1, OSError("ag")), (1, CALISIYOR), (359, red())), BITTI)
    def test_r04_ag_hatasi_sayilmaz(self):
        self.acl_sahte()
        ag = [http.client.IncompleteRead(b""), ssl.SSLCertVerificationError("x"), PermissionError(13, "x"),
              TimeoutError(), OSError("x")]
        self.yeni()
        self.assertEqual(self.surdur(*[(1000, h) for h in ag], tavan=5000), SURUYOR)
        self.assertEqual(self.uyari("uzun_suruyor"), 2)  # O-5: 41 sanal saatte 24 saatte bir yinelenir
        self.assertEqual(self.surdur((1, ag[0])), BITTI)
        for hata, tavan in ((ValueError("json"), 10), (red(), 360)):
            for n, son in ((tavan - 1, BITTI), (tavan, ALINAMADI)):
                self.yeni()
                self.assertEqual(self.surdur((n, hata)), son, (hata, n))
    def test_r04_value_error_bozuk_yanittir(self):  # D-2, D-3: json, organization ve git/kaynak ValueError'i ayni sinif
        ortam = dict(DEVIN_API_KEY="k", DEVIN_ORG_ID="org-" + "a" * 32, AGENT_OS_PILOT_QUOTA_ONLY="confirmed")
        for govde in (b"{", b"\xff", b'{"org_id": "baska"}', b"[]"):
            with patch.dict(os.environ, ortam), patch.object(http.client, "HTTPSConnection") as b, \
                    self.assertRaises(ValueError) as hata:
                b.return_value.getresponse.return_value = SimpleNamespace(status=200, read=lambda n: govde)
                pilot.api(session=SID)
            self.assertEqual(kurtarma.sinif(hata.exception), "bozuk", govde)
        for n, son in ((9, DOGRU), (10, ALINAMADI)):
            self.yeni("D205-VAL")
            iyi = self.d205("D205-VAL")
            with patch.object(pilot.evidence, "blobs_match", side_effect=[ValueError("source_sha")] * n + [True] * 9):
                self.assertEqual(self.surdur(task="D205-VAL", son=cevap("exit", None, iyi)), son)
            self.assertEqual(self.get, 10)
    def acl_sahte(self):
        """Windows'ta her genel gonderim soru metninin ACL'i icin PowerShell acar. Cok satirli tablolarda konu bu degil:
        izin adimi atlanir, metin yine diske yazilir. Gercek ACL yolu acl_sahte cagirmayan testlerde kosar."""
        def yaz(yol, metin, owner=False):
            Path(yol).write_text(metin, encoding="ascii")
            return True
        for ad, sahte in (("protect_directory", Mock()), ("_win_acl_write", yaz)):
            p = patch.object(control, ad, sahte)
            p.start()
            self.addCleanup(p.stop)
    def durum_tablosu(self, task, iyi, bozuk, kabul, hazirla):
        self.acl_sahte()
        for status, detail, son in [*[("exit", d, kabul) for d in (None, "", "finished")], ("suspended", "inactivity", kabul),
                                    *[("exit", d, DURDU) for d in ("error", "working", "user_request", "inactivity", "yeni")],
                                    *[(s, k, kabul if KOTA_KABUL else DURDU) for k in KOTA for s in ("suspended", "exit")],
                                    *[("suspended", d, DURDU) for d in ("user_request", "error", "yeni_deger", ["x"])],
                                    ("error", None, DURDU), ("yeni", None, DURDU), ("running", "waiting_for_approval", DURDU)]:
            with self.subTest(task=task, status=status, detail=detail):
                hazirla()
                self.assertEqual(self.surdur(task=task, son=cevap(status, detail, iyi)), son)
                self.assertEqual(self.uyari("cikti_kartta_degil"), son == DURDU)
                self.assertEqual(self.uyari("oturum_erken_bitmis_olabilir"), son == kabul and detail != "inactivity")
        for ad, cikti in bozuk.items():
            for status, detail in (("exit", None), ("suspended", KOTA[2])):
                with self.subTest(task=task, bozuk=ad, status=status):
                    hazirla()
                    self.assertEqual(self.surdur(task=task, son=cevap(status, detail, cikti)), DURDU)
                    self.assertEqual(self.uyari("cikti_kartta_degil"), 0)
    def test_r05_durum_tablosu_gen(self):
        bozuk = {"yok": None, "liste": [], "bos": dict(CIKTI, summary=""), "tur": dict(CIKTI, summary=5),
                 "eksik": dict(head_sha=SHA), "kodlanamaz": dict(CIKTI, summary="\ud800"), "sha": dict(CIKTI, head_sha="b" * 40)}
        self.durum_tablosu("GEN-01", CIKTI, bozuk, BITTI, self.yeni)
    def test_r05_durum_tablosu_gen_r(self):
        def hazirla():
            self.inceleme_ana()
            self.gonder("GEN-R-01", SID_R)
        self.durum_tablosu("GEN-R-01", CIKTI, {"yok": None}, BITTI, hazirla)
    def test_r05_durum_tablosu_d205(self):
        iyi = self.d205("D205-CIK")
        satir = [dict(iyi["files"][0], source_line=1)] + iyi["files"][1:]
        bozuk = {"yok": None, "blob": dict(iyi, report_blob="0" * 40), "satir": dict(iyi, files=satir),
                 "liste degil": dict(iyi, files=5), "gorev": dict(iyi, task_id="D205-X")}
        self.durum_tablosu("D205-CIK", iyi, bozuk, DOGRU, lambda: self.yeni("D205-CIK"))
    def test_r06_iki_is_parcacigi_tek_sonuc(self):
        self.yeni()
        kapi, hatalar, card = threading.Barrier(2), [], pilot.card_for("GEN-01")
        def fetch(session=None):
            kapi.wait(60)
            return cevap()(session)
        def kos():
            try:
                kurtarma._dongu(dict(card), SID, 0, fetch, lambda sn: None, lambda: 0)
            except BaseException as exc:
                hatalar.append(exc)
        isler = [threading.Thread(target=kos, daemon=True) for _ in range(2)]
        for i in isler:
            i.start()
        for i in isler:
            i.join(120)
            self.assertFalse(i.is_alive())
        self.assertEqual((hatalar, self.satir()), ([], ["SCHEDULED", "IN_PROGRESS", "WAITING_DECISION"]))
    def test_r07_sessiz_surede_baslayan_izlenir(self):
        def fetch(body=None, session=None):  # POST surerken baska servisin taramasi
            self.post += 1
            self.tara()
            self.saat += kurtarma.SESSIZ - 1
            self.tara()
            self.assertEqual(self.karar(), "SCHEDULED/pending")
            return dict(session_id=SID)
        self.gonder(fetch=fetch)
        self.saat += 1
        self.tara()
        self.assertEqual((self.karar(), self.post), (BITTI, 1))
    def test_r08_sessiz_sureyi_asan_gonderim(self):
        def fetch(body=None, session=None):
            self.post += 1
            self.acilis()
            return dict(session_id=SID)
        with self.assertRaises(ValueError):
            self.gonder(fetch=fetch)
        self.assertEqual((self.karar(), pilot.card_for("GEN-01")["session_id"], self.post), (BELIRSIZ, None, 1))
        self.assertNotIn(SID, self.path.read_text("utf8"))
        self.kapat_ve_yeni_gorev("GEN-01", "terminated", SID)
    def test_r09_iki_surec_tek_sonuc(self):
        spawn = mp.get_context("spawn")
        for eski in (False, True):
            self.yeni()
            kapi, kuyruk = spawn.Barrier(2), spawn.Queue()
            isler = [spawn.Process(target=yaris, args=(kapi, kuyruk, e)) for e in (eski, False)]
            try:
                for i in isler:
                    i.start()
                sonuc = [kuyruk.get(timeout=120) for _ in isler]
            finally:
                for i in isler:
                    i.join(30)
                    if i.is_alive():
                        i.terminate()
            self.assertEqual(([i.exitcode for i in isler], [n for _, n in sonuc]), ([0, 0], [1, 1]))
            hatalar = [h for h, _ in sonuc if h]
            self.assertTrue(not hatalar or eski and hatalar == ["ValueError"], hatalar)  # yalniz eski collect hata verebilir
            self.assertEqual((self.satir()[:2], len(self.satir())), (["SCHEDULED", "IN_PROGRESS"], 3))
            self.assertIn(self.karar(), (BITTI, *[ALINAMADI] * eski))
    def test_r10_bozuk_gunluge_yazilmaz(self):
        def yarim_satir():
            with self.path.open("ab") as f:
                f.write(b'{"seq":')
        def makbuz():
            klasor = control.token_dir() / "pilot-closures" / pilot.journal_id()
            klasor.mkdir(mode=0o700, parents=True)
            (klasor / "GEN-01-2.json").write_bytes(b"{")
        for boz in (yarim_satir, lambda: (self.root / "GEN-02.claim").write_bytes(b""), makbuz):
            self.yeni()
            boz()
            once, pause = self.path.read_bytes(), Mock(side_effect=[None, None, Dur])
            with self.assertRaises(Dur):
                kurtarma.bekci(self.fail, pause)
            self.assertEqual((self.path.read_bytes(), [c[0][0] for c in pause.call_args_list]), (once, [kurtarma.TUR] * 3))
            self.assertEqual(self.uyari("gunluk okunamadi"), 1)
    def test_r11_oturum_kimligi(self):
        self.yeni()
        for sid in (None, "", "devin-x", "../" + SID, 5, [SID]):
            kurtarma.surdur(dict(pilot.card_for("GEN-01"), session_id=sid), self.fail, self.fail)
        self.assertEqual(self.karar(), SURUYOR)
        self.assertEqual(self.surdur(son=lambda sid: cevap()(SID_2)), "ON_HOLD/session_mismatch")
        kurtarma.surdur(pilot.card_for("GEN-01"), self.fail, self.fail)  # biten kart yeniden okunmaz
    def sunucu_ac(self, kip, bitti):
        """Gercek `main()` surecini acar, bitti() olana dek bekler; /health kodu ve ciktiyi dondurur."""
        gunluk, metin, port, son = self.root / (kip + ".log"), "", None, time.monotonic() + 120
        with gunluk.open("wb") as cikis:
            p = subprocess.Popen([sys.executable, "-u", "-B", os.path.abspath(__file__), "--sunucu", kip], stdout=cikis,
                                 stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=stream.ROOT)
            try:
                while time.monotonic() < son and p.poll() is None and not (port and bitti(metin)):
                    time.sleep(0.2)
                    metin = gunluk.read_text("utf8", errors="replace")
                    port = re.search(r"control: http://127\.0\.0\.1:(\d+)", metin)
                self.assertTrue(port and p.poll() is None, metin)
                kod = control._req(int(port[1]), "GET", "/health")[0]
            finally:
                p.kill()  # OFIS_KAPAT gibi: temizlik kodu calismaz
                p.wait(30)
        return kod, gunluk.read_text("utf8", errors="replace")
    def test_r12_gercek_acilis_yolu(self):
        for kip, son, sarmal in (("duz", BITTI, 0), ("sarmal", BITTI, 1), ("takili", SURUYOR, 0)):
            with self.subTest(kip=kip):
                self.yeni()
                kod, metin = self.sunucu_ac(kip, lambda m: "GET" in m and self.karar() == son)
                self.assertEqual((kod, self.karar(), *map(metin.count, ("GET", "POST", "SARMAL"))), (200, son, 1, 0, sarmal))
                self.assertNotIn(SID, metin)
        self.yeni()
        (self.root / "GEN-02.claim").write_bytes(b"")  # R10: kilitli gunlukte servis yine yanit verir
        kod, metin = self.sunucu_ac("duz", lambda m: "gunluk okunamadi" in m)
        self.assertEqual((kod, metin.count("GET"), "gunluk okunamadi" in metin), (200, 0, True))
        self.temiz()
        acik = time.monotonic() + 3
        kod, metin = self.sunucu_ac("duz", lambda m: time.monotonic() > acik)
        self.assertEqual((kod, metin.count("GET"), self.path.exists()), (200, 0, False))  # bekleyen kart yok
    def test_r12_baslat_varsayilani_ve_hatalari(self):
        with patch.object(kurtarma, "threading") as t, patch.object(pilot, "api") as api:
            kurtarma.baslat()
            kurtarma.baslat(fetch=self.fail)
            self.assertEqual([c[1] for c in t.Thread.call_args_list],
                             [dict(target=kurtarma.bekci, args=(f,), daemon=True) for f in (api, self.fail)])
            t.Thread.side_effect = RuntimeError
            kurtarma.baslat()
        self.assertEqual(self.uyari("bekci baslatilamadi"), 1)
        srv = Mock(server_address=("", 1))
        with patch.object(control, "_persist", return_value=True), patch.object(control, "make_server", return_value=srv), \
                patch.object(office_pairing, "load_store_key"), patch.object(control, "TOKEN"), \
                patch.dict(sys.modules, {"office_pilot_kurtarma": None}), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(control.main(["--serve"]), 0)  # kurtarma yuklenemese de servis acilir
        self.assertEqual((srv.serve_forever.call_count, self.uyari("bekci baslatilamadi")), (1, 2))
    def test_r13_ciktida_sir_yok(self):
        self.acl_sahte()
        os.environ.update(DEVIN_API_KEY="gizli-anahtar", DEVIN_ORG_ID="org-" + "a" * 32)
        cikti = ""
        for y in ((288, red(401)), (60, red(404)), (3, red(429)), (10, ValueError("gizli hata " + SID)),
                  (1, PermissionError("api_unavailable")), (1, cevap("exit")), (1, cevap("error"))):
            self.yeni()
            self.surdur(y)
            cikti += self.stderr.getvalue()
        self.yeni()
        self.acilis(lambda sid: 1 / 0)
        cikti += self.stderr.getvalue()
        for durum in ("yetki_yok", "hiz_siniri", "ayar_eksik", "oturum_erken", "cikti_kartta", "uzun_suruyor", "surduruluyor"):
            self.assertIn("GEN-01 " + durum, cikti)
        for s in cikti.splitlines():
            self.assertRegex(s, r"^pilot kurtarma: GEN-01 [a-z_]+(, [a-z ]+)?$")
        for sir in (SID[6:], "gizli", str(self.root), "a" * 32):
            self.assertNotIn(sir, cikti)
    def test_r14_esitleme_acikken_yerel_okuma_yok(self):
        self.yeni()
        with patch.object(pilot.sync, "enabled", return_value=True), patch.object(pilot.sync, "pull"), \
                patch.object(pilot.sync, "push", return_value=True):
            self.assertEqual((self.acilis(), self.get), (SURUYOR, 0))
            self.temiz()
            self.yarim("GEN-01", "SCHEDULED")
            self.assertEqual((self.acilis(), self.get, self.post), (BELIRSIZ, 0, 0))
    def test_r15_eski_surum_okur(self):
        self.inceleme_ana()
        self.gonder("GEN-R-01", SID_R)
        self.assertEqual(self.surdur((360, red()), task="GEN-R-01"), ALINAMADI)
        paket = subprocess.run(["git", "archive", "--format=tar", TABAN, "tools"], cwd=stream.ROOT, capture_output=True)
        self.assertEqual(paket.returncode, 0, "taban surum nesnesi yok")
        with tempfile.TemporaryDirectory() as d:
            hedef = Path(d).resolve() / ".d209-pilot"
            for klasor in (hedef, hedef.parent / "tools"):
                klasor.mkdir()
            with tarfile.open(fileobj=io.BytesIO(paket.stdout)) as tar:
                for uye in tar:
                    if uye.isfile() and re.fullmatch(r"tools/\w+\.py", uye.name):
                        (hedef.parent / uye.name).write_bytes(tar.extractfile(uye).read())
            for f in [self.path, *self.root.glob("*.claim")]:
                (hedef / f.name).write_bytes(f.read_bytes())
            kod = ("import sys; sys.path.insert(0, 'tools'); import office_pilot as p\n"
                   "for t in ('GEN-01', 'GEN-R-01'): c = p.card_for(t); print(c['state'] + '/' + c['verification'])")
            out = subprocess.run([sys.executable, "-B", "-c", kod], cwd=hedef.parent, capture_output=True, text=True,
                                 timeout=120, env=dict(os.environ, **{stream.ENV: str(hedef / "pilot.jsonl")}))
        self.assertEqual(out.stdout.split(), [BITTI, ALINAMADI], out.stderr)
    def test_r16_gercek_gonderim_zinciri_ve_aralik(self):
        def zincir(task, sid, cikti=CIKTI):
            """O-3: _izle -> _surdur -> surdur gercek is parcaciginda kosar; collect uretimde cagrilmaz."""
            okuma, once = [], set(threading.enumerate())
            def fetch(body=None, session=None):
                if body:
                    return dict(session_id=sid)
                okuma.append(session)
                return (CALISIYOR if len(okuma) < 131 else cevap(cikti=cikti))(session)
            self.beklemeler = []
            with patch.object(kurtarma.surdur, "__defaults__", (self.ilerle, lambda: self.saat)), \
                    patch.object(pilot, "collect", side_effect=AssertionError) as collect:
                (pilot.submit(task, fetch) if task.startswith("D205-") else review.submit("GEN-01", fetch)
                 if task.startswith("GEN-R-") else pilot.submit_general(task, SORU, 1, fetch=fetch))
                for i in set(threading.enumerate()) - once:
                    i.join(120)
                    self.assertFalse(i.is_alive())
            self.assertEqual((okuma, collect.call_count), ([sid] * 131, 0))
            self.assertEqual(self.beklemeler, [5] * 120 + [30] * 10)
            return self.karar(task)
        self.assertEqual(zincir("D205-YOL", SID_2, self.d205("D205-YOL")), DOGRU)
        self.assertEqual(zincir("GEN-01", SID), BITTI)
        with patch.object(review, "ozet_oku", return_value="x"):  # ana sonucun okunmasi sayima girmesin
            self.assertEqual(zincir("GEN-R-01", SID_R), BITTI)
        self.yeni()
        self.assertEqual(self.surdur(son=CALISIYOR, tavan=400), SURUYOR)
        self.assertEqual((self.beklemeler, self.uyari("uzun_suruyor")), ([5] * 120 + [30] * 280, 1))
    def test_r17_canli_gonderimde_ag_hatasi(self):
        self.yeni()
        self.assertEqual((self.surdur(*[(1, TimeoutError()), (1, CALISIYOR)] * 9), self.post, self.get), (BITTI, 1, 19))
    def test_r18_beklerken_sonlanan_oturum(self):
        self.yeni()
        self.assertEqual(self.surdur((200, CALISIYOR), son=cevap("exit", None, None)), DURDU)
        self.kapat_ve_yeni_gorev("GEN-01", "terminated", SID)
    def test_r19_inceleme_karti_beklemede(self):
        def scheduled():
            self.yarim("GEN-R-01", "SCHEDULED")
            self.acilis()
        def in_progress():
            self.gonder("GEN-R-01", SID_R)
            self.surdur((60, red(404)), task="GEN-R-01")
        for hazirla, son, post in ((scheduled, BELIRSIZ, 1), (in_progress, ALINAMADI, 2)):
            self.inceleme_ana()
            hazirla()
            self.gonder("GEN-R-01", SID_2)  # inceleme_tekrari_yok: ayni kart doner
            self.assertEqual((self.karar("GEN-R-01"), self.post), (son, post))
            yeni = ortak.intent("GEN-YENI", task_text=SORU, acu=1)
            self.assertEqual((self.niyet(yeni), self.post), (409, post))
            detay = pilot.detail("GEN-01", cevap(), lambda sha: dict(state="unknown"))
            kabul = ortak.intent("GEN-01", mode="review", source_sha=SHA, outcome="accepted",
                                 detail_nonce=detay["detail_nonce"], **pilot.lookup("GEN-01")[1])
            self.assertEqual((self.niyet(kabul), self.karar()), (200, "DONE/closed_accepted"))
            self.kapat_ve_yeni_gorev("GEN-R-01", "terminated", SID_R)
    def test_r20_yarim_gonderim_ve_yerel_hata(self):
        for durum, son, post in (("IN_PROGRESS", BITTI, 1), ("SCHEDULED", BELIRSIZ, 0)):  # a, b
            self.temiz()
            self.yarim("GEN-01", durum)
            self.assertEqual((self.acilis(), self.post), (son, post))
        self.yeni()
        card = pilot.card_for("GEN-01")
        with patch.object(pilot, "locked", side_effect=RuntimeError):  # c
            kurtarma.surdur(card, cevap(), self.ilerle, lambda: self.saat)
        self.assertEqual((self.karar(), self.uyari("yerel_hata")), (SURUYOR, 1))
        self.assertEqual((self.acilis(), self.post), (BITTI, 1))
        self.yeni()
        is_ = self.is_.Thread.call_args[1]
        with patch.dict(sys.modules, {"office_pilot_kurtarma": None}):  # d
            is_["target"](*is_["args"])
        self.assertEqual(self.stderr.getvalue(), "pilot kurtarma: izleyici baslatilamadi\n")
        self.assertEqual((self.acilis(), self.post), (BITTI, 1))
    def test_r20_izleyici_baslatilamaz(self):  # e, O-1
        kapali = Mock(write=Mock(side_effect=ValueError))  # uyari da yazilamiyor
        for hata, cikis in ((RuntimeError, self.stderr), (OSError("gizli"), self.stderr), (OSError, kapali)):
            self.temiz()
            with patch.object(pilot, "threading") as t, contextlib.redirect_stderr(cikis):
                t.Thread.side_effect = hata
                card = pilot.submit_general("GEN-01", SORU, 1, fetch=lambda body: dict(session_id=SID))
            self.assertEqual((card["state"], self.karar()), ("IN_PROGRESS", SURUYOR))
            self.assertEqual(pilot.metin_oku(pilot.journal_id(), card), SORU)  # soru metni silinmedi
            self.assertEqual(self.stderr.getvalue(), "pilot kurtarma: izleyici baslatilamadi\n" * (cikis is self.stderr))
        with patch.object(pilot, "threading") as t:
            t.Thread.side_effect = OSError
            self.temiz()
            self.assertEqual(pilot.submit("D205-IP", lambda body: dict(session_id=SID))["state"], "IN_PROGRESS")
    def test_r20_tek_izleyici_ve_bos_tarama(self):
        self.yeni()
        kurtarma.IZLENEN.add(SID)  # canli izlenen oturuma ikinci izleyici yok
        self.assertEqual((len(self.tara()), self.get), (1, 0))
        kurtarma.surdur(pilot.card_for("GEN-01"), self.fail, self.fail)
        self.assertEqual(self.acilis(), BITTI)
        with patch.object(pilot, "locked", wraps=pilot.locked) as okuma, self.assertRaises(Dur):
            kurtarma.bekci(self.fail, Mock(side_effect=[None] * 49 + [Dur]))
        self.assertEqual(okuma.call_count, 1)  # bosta gunluk bir kez okunur
    def test_r21_ayar_ve_yerel_izin_ayri(self):
        for metin in ("api_unavailable", "quota_unconfirmed"):
            self.yeni()
            self.assertEqual(self.surdur((500, PermissionError(metin))), BITTI)
            self.assertEqual((self.uyari("ayar_eksik"), set(self.beklemeler)), (1, {30}))
        self.yeni()  # O-5: ayar eksikligi tavansiz; 6001 x 30 sn = 50 saat, uyari 0, 24 ve 48. saatte
        self.assertEqual(self.surdur((6001, PermissionError("api_unavailable"))), BITTI)
        self.assertEqual((self.uyari("ayar_eksik"), self.uyari("uzun_suruyor")), (3, 3))
        self.yeni()
        card = pilot.card_for("GEN-01")
        with patch.object(pilot, "locked", side_effect=PermissionError(13, "x")):
            kurtarma.surdur(card, cevap(), self.ilerle, lambda: self.saat)
        self.assertEqual((self.uyari("ayar_eksik"), self.uyari("yerel_hata"), len(self.beklemeler)), (0, 1, kurtarma.YEREL - 1))
        self.assertEqual(self.acilis(), BITTI)
    def test_r22_http_siniflari(self):
        self.acl_sahte()
        ortam = dict(DEVIN_API_KEY="k", DEVIN_ORG_ID="org-" + "a" * 32, AGENT_OS_PILOT_QUOTA_ONLY="confirmed")
        for kod in (401, 403, 404, 429, 500):
            yanit = SimpleNamespace(status=kod)  # read yok: red govdesi okunmaz
            with patch.dict(os.environ, ortam), patch.object(http.client, "HTTPSConnection") as b, \
                    self.assertRaises(OSError) as hata:
                b.return_value.getresponse.return_value = yanit
                pilot.api(session=SID)
            self.assertEqual((type(hata.exception), str(hata.exception), hata.exception.kod), (OSError, "api_error", kod))
        for kod, tavan, ara in ((401, 288, 300), (403, 288, 300), (404, 60, 30), (500, 360, 5)):
            for n, son in ((tavan - 1, BITTI), (tavan, ALINAMADI)):
                self.yeni()
                self.assertEqual(self.surdur((n, red(kod))), son, (kod, n))
                self.assertEqual((self.beklemeler[0], self.uyari("yetki_yok")), (ara, kod in (401, 403)))
        for arada, son in ((CALISIYOR, BITTI), (OSError("ag"), ALINAMADI)):  # yalniz basarili okuma sifirlar
            self.yeni()
            self.assertEqual(self.surdur((59, red(404)), (1, arada), (59, red(404))), son)
        self.yeni()
        self.assertEqual(self.surdur((1000, red(429)), (1, CALISIYOR), (1, red(429))), BITTI)
        self.assertEqual(self.beklemeler[:5] + self.beklemeler[-1:], [60, 120, 240, 300, 300, 60])
        self.assertEqual(self.uyari("hiz_siniri"), 4)  # 83 sanal saat
    def test_r23_bitis_notu_sonucu_etkilemez(self):
        self.yeni()
        with patch.object(pilot, "cikti_gecerli", side_effect=RuntimeError) as c:
            self.assertEqual((self.surdur(son=cevap("error")), c.call_count), (DURDU, 1))
        self.yeni()
        with patch.object(kurtarma, "yaz", side_effect=OSError) as c:
            self.assertEqual((self.surdur(son=cevap("exit")), c.call_count), (BITTI, 1))
    def test_r24_bulut_toplayici(self):
        ortam = dict(AGENT_OS_PILOT_SYNC="1", DEVIN_ORG_ID="org-" + "a" * 32, DEVIN_API_KEY="k", GITHUB_ACTIONS="true",
                     AGENT_OS_PILOT_QUOTA_ONLY="confirmed", PILOT_COLLECT_BUDGET="1", PILOT_COLLECT_INTERVAL="1", GH_TOKEN="")
        self.addCleanup(setattr, pilot, "_LENIENT_CLOSE", False)
        self.yeni()
        with patch.dict(os.environ, ortam), patch.object(pilot.sync, "pull"), \
                patch.object(pilot.sync, "push", return_value=True), patch.object(pilot, "api") as api:
            for kod in (401, 404, 429, 500):
                api.side_effect = red(kod)
                self.assertEqual((cloud.main(), self.karar()), (3, SURUYOR))
            api.side_effect = cevap("exit")
            self.assertEqual((cloud.main(), self.karar()), (0, BITTI))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--sunucu"]:
        raise SystemExit(sunucu(sys.argv[2]))
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(KurtarmaTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_kurtarma")
    raise SystemExit(0 if result.wasSuccessful() else 1)
