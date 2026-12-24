"""D-258 kilit kurtarma testleri (K1-K15). Cevrimdisi; saglayici sahte, gunluk gecici `.d209-*` dizininde."""
import contextlib, io, json, os, re, subprocess, sys, threading, time, unittest
from pathlib import Path
from unittest.mock import patch

import office_control as control
import office_pilot as pilot
import office_pilot_kilit as kilit
import office_pilot_kurtarma as kurtarma
import office_pilot_review as review
import office_stream as stream
import test_office_pilot as ortak
import test_pilot_kurtarma as taban  # yalniz yardimcilar; testleri burada yeniden kosulmaz

SHA, BELIRSIZ = taban.SHA, taban.BELIRSIZ
Dur = taban.Dur
ARAC = [sys.executable, "-B", str(Path(kilit.__file__))]


class KilitTests(unittest.TestCase):
    temiz, bellek_sil, gonder, karar, satir = (getattr(taban.KurtarmaTests, ad) for ad in
                                               ("temiz", "bellek_sil", "gonder", "karar", "satir"))
    sunucu_ac = taban.KurtarmaTests.sunucu_ac
    surdur, ilerle, tara = (getattr(taban.KurtarmaTests, ad) for ad in ("surdur", "ilerle", "tara"))
    def setUp(self):
        if os.name == "nt" and self._testMethodName != "test_k14_gercek_acl_ve_surec":
            def yaz(yol, metin, owner=False):  # her PowerShell ~0,5 sn; gercegi K14 olcer
                with open(yol, "x", encoding="ascii", newline="") as out:
                    out.write(metin)
                return True
            for ad, sahte in (("_win_acl_write", yaz), ("protect_directory", lambda yol: None),
                              ("win_acl_verify_many", lambda yollar, owner=False: True), ("_win_acl_verify", lambda yol, owner=False: True)):
                p = patch.object(control, ad, sahte)
                p.start()
                self.addCleanup(p.stop)
        taban.KurtarmaTests.setUp(self)
    def arac(self, *argv):
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            kod = kilit.main(list(argv))
        return kod, cikti.getvalue()
    def onay(self):
        kod, metin = self.arac()
        self.assertEqual(kod, 1, metin)
        return re.search("ONAY SHA: ([0-9a-f]{64})", metin)[1], metin
    def dosyalar(self):
        kokler = (self.root, control.token_dir())
        return {str(p): (p.read_bytes(), p.stat().st_mtime_ns) for k in kokler for p in k.rglob("*") if p.is_file()}
    def ret(self, kod, *argv):
        once = self.dosyalar()
        sonuc, metin = self.arac(*argv)
        self.assertEqual((sonuc, metin.split(" · ")[1]), (3, kod), metin)
        self.assertEqual(self.dosyalar(), once)
    def hazirla(self, task):
        self.temiz()
        if task.startswith("GEN-R-"):
            self.gonder("GEN-" + task[6:])
            self.surdur(task="GEN-" + task[6:])
    def kes(self, task, boy=None, satir_sonu=b"\n"):
        """Gonderim, claim yazildiktan ve gunluk satirindan ONCE surec olmus gibi kesilir; claim `boy` bayta iner."""
        self.hazirla(task)
        once = self.post
        with patch.object(pilot, "append_card", side_effect=Dur), patch.object(pilot, "metin_sil"), self.assertRaises(Dur):
            self.gonder(task)
        self.assertEqual(self.post, once)
        self.claim = self.root / (task + ".claim")
        self.claim.write_bytes((SHA.encode() + satir_sonu if not task.startswith("D205-") else
                                self.claim.read_bytes().strip() + satir_sonu)[:boy])
        with self.assertRaises(FileExistsError):
            pilot.card_for(task)
        return once
    def incelemede(self):
        self.temiz()
        self.gonder("GEN-01")
        self.surdur()
    def makbuzla_kes(self, sonuc):
        """Kapanis makbuzu yazildi, satiri yazilamadi."""
        self.temiz()
        self.gonder("GEN-01")
        if sonuc == "terminated":
            self.surdur(son=taban.cevap("error"))
            govde = ortak.close_body("GEN-01", "terminated", taban.SID)
            cagri = lambda: pilot.close_task(govde, True)
        else:
            self.surdur()
            card, hedef, _ = pilot.lookup("GEN-01")
            govde = dict(hedef, source_sha=card["source_sha"], outcome=sonuc, _approval="a" * 32,
                         detail_nonce=pilot.issue_nonce("GEN-01", hedef["event_sha256"]), task_id="GEN-01")
            cagri = lambda: pilot.close_task_review(govde, True)
        with patch.object(pilot, "append_card", side_effect=Dur), self.assertRaises(Dur):
            cagri()
        self.makbuz, = (control.token_dir() / "pilot-closures" / pilot.journal_id()).iterdir()
        with self.assertRaises(ValueError):
            pilot.card_for("GEN-01")

    def test_k01_rezervasyon_tablosu(self):
        for task in ("GEN-01", "D205-01", "GEN-R-01"):
            for boy, sonu in ((0, b"\n"), (17, b"\n"), (40, b"\n"), (None, b"\n"), (41, b"\r\n"), (None, b"\r\n")):
                with self.subTest(task=task, boy=boy, sonu=sonu):
                    once = self.kes(task, boy, sonu)
                    eski = self.claim.read_bytes()
                    onay, metin = self.onay()
                    self.assertIn("oturum acilmis OLABILIR", metin)
                    self.assertNotRegex(metin.lower(), "gonderilmedi|not_created")
                    kod, metin = self.arac("--kurtar", onay)
                    self.assertEqual(kod, 0, metin)
                    self.assertTrue(self.claim.read_bytes().startswith(eski))
                    self.assertEqual((self.karar(task), self.post), (BELIRSIZ, once))
                    self.assertEqual(self.satir()[-2:], ["SCHEDULED", "ON_HOLD"])
                    self.assertEqual(self.arac()[0], 0)
        self.assertEqual(self.karar("GEN-01"), taban.BITTI)  # GEN-R: ana kart etkilenmedi
    def test_k02_sonrasi_normal_kapanis(self):
        self.kes("GEN-01", 17)
        self.arac("--kurtar", self.onay()[0])
        with self.assertRaises(pilot.Busy):
            self.gonder("GEN-02")
        self.assertEqual((self.gonder("GEN-01")["verification"], self.post), ("submission_uncertain", 0))
        self.assertTrue(pilot.close_task(ortak.close_body("GEN-01", "not_created", None), True))
        self.assertEqual((self.gonder("GEN-02")["state"], self.post), ("IN_PROGRESS", 1))
        self.temiz()  # karsi ornek: POST yapildi, satir sonradan kayboldu; diskteki goruntu ayni
        self.gonder("GEN-01")
        self.path.write_bytes(b"")
        self.assertEqual(self.arac("--kurtar", self.onay()[0])[0], 0)
        self.assertEqual((self.gonder("GEN-01")["verification"], self.post), ("submission_uncertain", 1))
    def test_k03_tam_makbuz(self):
        for sonuc, son in (("accepted", "DONE/closed_accepted"), ("rejected", "ON_HOLD/closed_rejected"),
                           ("terminated", "ON_HOLD/closed_terminated")):
            with self.subTest(sonuc=sonuc):
                self.makbuzla_kes(sonuc)
                baytlar = self.makbuz.read_bytes()
                onay, metin = self.onay()
                self.assertIn("Karar makbuzdan aynen alinir: " + sonuc, metin)
                self.assertEqual(self.arac("--kurtar", onay)[0], 0)
                self.assertEqual((self.karar(), self.makbuz.read_bytes()), (son, baytlar))
    def test_k04_bozuk_makbuz(self):
        self.makbuzla_kes("accepted")
        tam = self.makbuz.read_bytes()
        for icerik, kod in ((b"", "makbuz_yarim"), (tam[:60], "makbuz_yarim"), (tam + b" ", "makbuz_yarim"),
                            (tam.replace(b'"operator":"Rubi"', b'"operator":"Baska"'), "sonuc_dogrulanamadi"),
                            (tam.replace(SHA.encode(), b"b" * 40), "sonuc_dogrulanamadi")):
            with self.subTest(kod=kod, boy=len(icerik)):
                self.makbuz.write_bytes(icerik)
                self.ret(kod)
    def test_k05_gunluk_retleri(self):
        self.kes("GEN-01")
        for icerik in (b'{"seq": 1', b"x"):
            self.path.write_bytes(icerik)
            self.ret("yarim_satir")
        self.path.write_bytes(b"{}\n")
        self.ret("gunluk_bozuk")
        self.path.write_bytes(b"")
        (self.root / "GEN-02.claim").write_bytes(b"")
        self.ret("birden_fazla")
        (self.root / "GEN-02.claim").unlink()
        self.path.unlink()
        self.ret("gunluk_yok")
        self.assertFalse(self.path.exists())
    def test_k06_claim_retleri(self):
        self.kes("GEN-01")
        for icerik in (b"zz", SHA.upper().encode(), SHA.encode() + b"\n\n", b"\n"):
            self.claim.write_bytes(icerik)
            self.ret("claim_icerigi")
        self.claim.rename(self.root / "baska.claim")
        self.ret("claim_adi")
        self.kes("GEN-R-01")
        self.claim.write_bytes(b"b" * 40)
        self.ret("inceleme_bagi")
        self.claim.write_bytes(b"")
        os.utime(self.claim, (time.time() - 3600,) * 2)
        self.ret("claim_eski")
        self.temiz()
        self.gonder("GEN-01")
        (self.root / "GEN-02.claim").write_bytes(b"")
        self.ret("acik_kart")
        if os.name != "nt":
            self.kes("GEN-01")
            hedef = self.root / "hedef"
            self.claim.rename(hedef)
            self.claim.symlink_to(hedef)
            self.ret("okunamadi")
    def test_k07_esitleme_acik(self):
        self.kes("GEN-01")
        with patch.dict(os.environ, {"AGENT_OS_PILOT_SYNC": "1"}), patch.object(pilot.sync, "git", side_effect=AssertionError):
            self.ret("esitleme_acik")
    def test_k08_onay_duruma_bagli(self):
        self.kes("GEN-01", 17)
        onay, _ = self.onay()
        self.ret("onay_eski", "--kurtar", "0" * 64)
        self.claim.write_bytes(SHA.encode()[:18])
        self.ret("onay_eski", "--kurtar", onay)
        onay, _ = self.onay()
        pilot.metin_sil(pilot.journal_id(), "GEN-01")  # onerilen kaydin ozeti degisir
        self.ret("onay_eski", "--kurtar", onay)
        onay, metin = self.onay()
        self.assertIn("Soru metni bulunamadi", metin)
        self.assertEqual([self.arac("--kurtar", onay)[0] for _ in range(2)], [0, 0])
        self.assertEqual(len(self.satir()), 2)  # ikinci calistirma yazmaz
        for argv in (["--kurtar"], ["--kurtar", "x"], ["--sil", onay], [onay]):
            self.assertEqual(self.arac(*argv)[0], 2)
    def test_k09_salt_okur_ve_kilitsiz(self):
        self.temiz()
        self.gonder("GEN-01")
        for hazir in (lambda: None, lambda: self.kes("GEN-01", 5), lambda: self.makbuzla_kes("accepted")):
            hazir()
            once = self.dosyalar()
            self.arac()
            self.assertEqual(self.dosyalar(), once)
    def test_k10_her_adimda_olum(self):
        """Hata enjeksiyonu: her yazma cagrisinin oncesi ve sonrasi. Ikinci calistirma isi tamamlar."""
        adimlar = [(kilit, "iz_yaz", 1), (kilit, "claim_tamamla", 1), (pilot, "append_card", 1), (pilot, "append_card", 2)]
        for modul, ad, sira in adimlar:
            for sonra in (False, True):
                for hata in (Dur, OSError):
                    with self.subTest(ad=ad, sira=sira, sonra=sonra, hata=hata.__name__):
                        self.kes("GEN-01", 17)
                        onay, sayac, asil = self.onay()[0], [], getattr(modul, ad)
                        def kesik(*args):
                            sayac.append(1)
                            if len(sayac) == sira and not sonra:
                                raise hata
                            asil(*args)
                            if len(sayac) == sira:
                                raise hata
                        with patch.object(modul, ad, kesik), contextlib.suppress(Dur, OSError):
                            self.assertEqual(self.arac("--kurtar", onay)[0], 3)
                        kod, _ = self.arac()
                        if kod == 1:
                            self.assertEqual(self.arac("--kurtar", self.onay()[0])[0], 0)
                        if self.karar() != BELIRSIZ:  # iki satir arasinda olum: D-252 taramasi devralir
                            self.assertEqual((ad, self.karar()), ("append_card", "SCHEDULED/pending"))
                            self.tara()
                            self.saat += kurtarma.SESSIZ
                            self.tara()
                        self.assertEqual((self.karar(), self.satir(), self.post), (BELIRSIZ, ["SCHEDULED", "ON_HOLD"], 0))
        self.kes("GEN-01", 17)
        onay, _ = self.onay()
        asil = control.private_path
        def izinsiz(yol, *args):
            pilot.require("pilot-kurtarma" not in str(yol))
            asil(yol, *args)
        with patch.object(control, "private_path", izinsiz):
            self.assertIn("iz_yazilamadi", self.arac("--kurtar", onay)[1])
        self.assertEqual((self.path.read_bytes(), self.claim.read_bytes()), (b"", SHA.encode()[:17]))
    def test_k11_iz_ve_cikti_sizdirmaz(self):
        self.kes("GEN-01", 17)
        with patch.dict(os.environ, {"DEVIN_API_KEY": "gizli-anahtar"}):
            onay, metin = self.onay()
            metin += self.arac("--kurtar", onay)[1]
        iz, = (control.token_dir() / "pilot-kurtarma").rglob("*.json")
        kayit = json.loads(iz.read_text(encoding="ascii"))
        self.assertEqual((kayit["eski_claim"], kayit["onay"], kayit["durumlar"][-1]), ("a" * 17, onay, BELIRSIZ))
        for yasak in (taban.SORU, "gizli-anahtar", str(self.root), str(control.token_dir())):
            self.assertNotIn(yasak, metin + iz.read_text(encoding="ascii"))
        if os.name != "nt":
            self.assertEqual([p.stat().st_mode & 0o777 for p in (iz.parent.parent, iz.parent, iz)], [0o700, 0o700, 0o600])
    def test_k12_canli_gonderim_ve_bekci(self):
        """Gonderim claim ile satir arasindayken arac bekler ve canli claim'i sahipsiz sanmaz."""
        self.temiz()
        kapida, birak, sonuc, asil = threading.Event(), threading.Event(), [], pilot.append_card
        def yavas(handle, card, role):
            if card["state"] == "SCHEDULED":
                kapida.set()
                birak.wait(30)
            asil(handle, card, role)
        with patch.object(pilot, "append_card", yavas):
            g = threading.Thread(target=self.gonder)
            g.start()
            self.assertTrue(kapida.wait(30))
            surec = subprocess.Popen(ARAC, stdout=subprocess.PIPE, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            with self.assertRaises(subprocess.TimeoutExpired):
                surec.wait(2)
            birak.set()
            g.join(30)
        self.assertIn("KILIT YOK", surec.communicate(timeout=30)[0])
        self.assertEqual((self.karar(), self.post), (taban.SURUYOR, 1))
        self.kes("GEN-01")
        onay, _ = self.onay()
        with self.assertRaises(FileExistsError):
            self.tara()  # kilitli pilotta bekci karta dokunamaz
        araya = lambda *a: (asil(*a), self.assertFalse(tarandi.is_set()))
        tarandi = threading.Event()
        bekci = threading.Thread(target=lambda: (self.tara(), tarandi.set()))
        def ilk(*a):
            if not bekci.ident:
                bekci.start()
            araya(*a)
        with patch.object(pilot, "append_card", ilk):
            self.assertEqual(self.arac("--kurtar", onay)[0], 0)
        bekci.join(30)
        self.assertEqual((tarandi.is_set(), self.karar(), len(self.satir())), (True, BELIRSIZ, 2))
    def test_k13_ayar_kaynagi(self):
        self.kes("GEN-01")
        with patch.dict(os.environ), patch.object(kilit.subprocess, "run") as run:
            for kod, deger, ret in ((1, "", "pilot_ayari_yok"), (0, "../kacis", "pilot_ayari_yok"), (0, ".d209-olmayan-dizin", "gunluk_yok")):
                os.environ.pop(stream.ENV, None)
                run.return_value = subprocess.CompletedProcess([], kod, deger, "")
                self.ret(ret)
            self.assertFalse((Path(stream.ROOT) / ".d209-olmayan-dizin").exists())
    def test_k14_gercek_acl_ve_surec(self):
        """Gercek ACL, gercek surecler: iki kopya ayni anda; yalniz biri yazar. Windows'ta claim baska surecte acik."""
        self.kes("GEN-01", 17)
        onay, _ = self.onay()
        ortam = dict(os.environ, PYTHONIOENCODING="utf-8")
        if os.name == "nt":
            tut = ("import ctypes,sys;h=ctypes.windll.kernel32.CreateFileW(sys.argv[1],0x80000000,1,None,3,0,None);"
                   "print(h!=-1,flush=True);sys.stdin.read()")  # yalniz okuma paylasimi: yazma acilisi reddedilir
            p = subprocess.Popen([sys.executable, "-c", tut, str(self.claim)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            self.assertEqual(p.stdout.readline().strip(), "True")
            self.assertIn("yarida_kaldi", self.arac("--kurtar", onay)[1])
            self.assertEqual((self.path.read_bytes(), self.claim.read_bytes()), (b"", SHA.encode()[:17]))
            p.communicate("")
        ikisi = [subprocess.Popen(ARAC + ["--kurtar", onay], stdout=subprocess.PIPE, text=True, encoding="utf-8", env=ortam) for _ in range(2)]
        ciktilar = sorted(p.communicate(timeout=60)[0] for p in ikisi)
        self.assertEqual([p.returncode for p in ikisi], [0, 0], ciktilar)
        self.assertTrue(ciktilar[0].startswith("KILIT YOK") and ciktilar[1].startswith("TAMAMLANDI"), ciktilar)
        self.assertEqual((self.karar(), len(self.satir())), (BELIRSIZ, 2))
        izler = list((control.token_dir() / "pilot-kurtarma").rglob("*.json"))
        self.assertTrue(control.win_acl_verify_many(izler, owner=True) if os.name == "nt" else len(izler) == 1)
    def test_k15_acik_servis(self):
        """Gercek main() ve bekci kilitli gunlukte calisirken kurtarma; servis yeniden baslatilmaz."""
        self.kes("GEN-01", 17)
        kodlar = []
        def bak(metin):
            if "gunluk okunamadi" not in metin:
                return False
            if not kodlar:
                kodlar.append(self.arac("--kurtar", self.onay()[0])[0])
            return True
        kod, metin = self.sunucu_ac("duz", bak)
        self.assertEqual((kod, kodlar, self.karar(), len(self.satir())), (200, [0], BELIRSIZ, 2))
        self.assertEqual((metin.count("GET"), metin.count("POST")), (0, 0))


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(KilitTests))
    if result.wasSuccessful() and not result.skipped:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_kilit")
    raise SystemExit(0 if result.wasSuccessful() else 1)
