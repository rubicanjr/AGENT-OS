"""D-255 calisma durumu testleri (R1-R11). Offline: saglayici sahte, saat sanal; gercek oturum yok."""
import http.client, json, os, sys, threading, time, unittest
from types import SimpleNamespace
from unittest.mock import patch

import office_control as control
import office_pilot as pilot
import office_pilot_durdur as durdur
import office_pilot_durum as durum
import office_pilot_kurtarma as kurtarma
import office_pilot_sync as sync
import test_pilot_kurtarma as kur  # yalniz yardimcilar
from test_pilot_kurtarma import CALISIYOR, CIKTI, SHA, SID, SID_2, SORU, cevap, red

K = kur.KurtarmaTests
HATALAR = [("ag", ConnectionResetError("gizli-hata")), ("ag", PermissionError(13, "gizli-hata")), ("ag", http.client.IncompleteRead(b"")),
           ("red", red(500)), ("yetki", red(401)), ("yetki", red(403)), ("yok", red(404)), ("hiz", red(429)),
           ("bozuk", ValueError("gizli-hata")), ("ayar", PermissionError("api_unavailable"))]
GECIKTI, DURDU = "Durum  Okuma gecikti; ofis kendisi yeniden dener", "Durum  Okuma durdu; OFIS_KAPAT, sonra OFIS_AC"
CALISIR = "Durum  Görev çalışıyor"


class DurumTests(unittest.TestCase):
    for ad in ("bellek_sil", "ilerle", "surdur", "tara", "karar", "satir", "uyari", "niyet", "yarim", "gonder", "acl_sahte",
               "kapat_ve_yeni_gorev", "inceleme_ana", "d205", "sunucu_ac"):
        locals()[ad] = getattr(K, ad)
    del ad
    def setUp(self):
        K.setUp(self)
        if not any(r in self._testMethodName for r in ("r07", "r10")):  # gercek ACL: R07 kapanis makbuzu dogrular, R10 gonderir; digerlerinde Windows CI suresi dar
            self.acl_sahte()
        self.an, self.duvar = 10000.0, None  # monotonic ve (istenirse) duvar saati
        saat = SimpleNamespace(monotonic=lambda: self.an, time=lambda: self.duvar or time.time(), strptime=time.strptime)
        for p in (patch.object(durum, "time", saat), patch.object(durum, "ACILIS", 0.0)):
            p.start()
            self.addCleanup(p.stop)
    def temiz(self):
        K.temiz(self)
        for bellek in (durum.KAYIT, durdur.SURUYOR, durdur.DENEME, durdur.SONUC, durdur.ILK):
            bellek.clear()
    def oku(self, yanit, sid=SID):
        """Tek toplayici okumasi; gercek sarmalayici ve siniflandirici."""
        def fetch(session=None):
            if isinstance(yanit, BaseException):
                raise yanit
            return yanit(session)
        try:
            return kurtarma._izlenen(sid, fetch)(session=sid)
        except Exception as exc:
            return exc
    def calisma(self, task="GEN-01", stop=None):
        card, target, _ = pilot.lookup(task)
        return durum.satirlar(card, target, stop)
    def son(self, **ek):
        return self.calisma(**ek)[2]
    def istemci(self):
        """Gercek Control HTTP sunucusu."""
        srv = control.make_server(0, token=self.pairing.key)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        def cagir(govde):
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=30)
            try:
                c.request("POST", "/pilot", json.dumps(govde), {"Origin": control.ORIGIN, "Content-Type": "application/json",
                                                                "X-Office-Session": self.session})
                r = c.getresponse()
                return r.status, json.loads(r.read())
            finally:
                c.close()
        return cagir

    def test_r01_yanit_ve_istisna_aynen_gecer(self):
        veri, sayac = dict(status="running", status_detail="working"), []
        def fetch(session):
            sayac.append(session)
            return veri
        self.assertIs(kurtarma._izlenen(SID, fetch)(session=SID), veri)
        self.assertEqual(sayac, [SID])
        for ad, exc in HATALAR:
            with self.subTest(hata=repr(exc)):
                self.assertIs(self.oku(exc), exc)
                self.assertEqual(durum.KAYIT[SID]["hata"], ad)
        def dur(session):
            raise kur.Dur
        with self.assertRaises(kur.Dur):
            kurtarma._izlenen(SID, dur)(session=SID)

    def test_r02_izleme_bozulsa_da_toplanir(self):
        for p in (patch.object(durum, "KAYIT", None), patch.object(durum, "KILIT", None),
                  patch.object(durum, "izle", side_effect=RuntimeError), patch.dict(sys.modules, office_pilot_durum=None)):
            self.temiz()
            self.gonder()
            with p:
                self.assertEqual(self.surdur((2, CALISIYOR), (1, red(500))), kur.BITTI)
            self.assertEqual(self.get, 4)
        cagir = self.istemci()
        for p, beklenen in ((patch.object(durum, "NEDEN", None), ["Çalışma durumu okunamadı"]), (patch.object(control, "durum", None), None)):
            with p:
                kod, yanit = cagir(dict(task_id="GEN-01"))
            self.assertEqual((kod, yanit.get("calisma"), yanit["card"]["verification"]), (200, beklenen, "operator_review"))
        self.assertEqual(cagir(dict(task_id="GEN-YOK")), (404, {"card": None}))

    def test_r03_sizinti_yok(self):
        gizli = [SID, SID[6:], SORU, CIKTI["summary"], "gizli-hata", "gizli-deger", "<img", SHA, str(self.root), "GEN-01"]
        yanitlar = [cevap(s, d, CIKTI) for s, d in (("<img gizli-deger>", None), ("running", "<img gizli-deger>"), ("gizli-deger", "working"),
                                                   (["gizli-deger"], None), ("running", "working"))]
        self.gonder()
        metin = ""
        for y in yanitlar + [lambda sid: "gizli-deger"] + [exc for _, exc in HATALAR]:
            self.oku(y)
            metin += "\n".join(self.calisma()) + "\n"
        self.surdur()
        metin += "\n".join(self.calisma())
        self.assertEqual([g for g in gizli if g in metin], [])
        self.assertLessEqual(set(vars(durum)["KAYIT"][SID]), {"bas", "deneme", "basari", "hata", "durum"})

    def test_r04_sozluk_eksiksiz(self):
        beklenen = pilot.UNCERTAIN | pilot.DELIVERY | {"operator_review", "pin_mismatch", "api_unavailable", "quota_unconfirmed"} | {
            "closed_" + s for s in ("accepted", "rejected", "terminated", "not_created")}
        self.assertEqual(set(durum.NEDEN), beklenen)
        self.assertEqual(set(durum.HATA), {"ag", "ayar", *kurtarma.SINIR, *kurtarma.KOD.values()})
        kart = dict(task_id="GEN-01", state="ON_HOLD", verification="yeni_kod", session_id=SID)
        self.assertEqual(durum.satirlar(kart, None), ["Süre  bilinmiyor", "Durum  Bilinmeyen durum"])

    def test_r12_yetki_bekleme_suresi(self):
        """D-277: ekrandaki sure kurtarma beklemesiyle ayni; sure dolana kadar metin degismez, sonra okuma kendiliginden donur."""
        dk = kurtarma.SINIR["yetki"][1] // 60
        tavan_saat = kurtarma.SINIR["yetki"][0] * kurtarma.SINIR["yetki"][1] // 3600
        self.assertIn(f"{dk} dk arayla yeniden dener", durum.HATA["yetki"])
        self.assertIn(f"{tavan_saat} saat sonra durur", durum.HATA["yetki"])
        self.assertIn("OFIS_KAPAT, sonra OFIS_AC", durum.HATA["yetki"])
        self.gonder()
        for kod in (401, 403):
            self.oku(CALISIYOR)
            self.oku(red(kod))
            for gecen in (0, 121, dk * 60 - 1):
                self.an += gecen
                self.assertEqual(self.son(), "Durum  " + durum.HATA["yetki"], (kod, gecen))
                self.an -= gecen
        self.oku(CALISIYOR)
        self.assertEqual(self.son(), CALISIR)

    def test_r05_sessizlik_sinirlari(self):
        self.gonder()
        self.assertEqual(self.calisma()[1:], ["Son başarılı okuma  henüz yok", "Durum  İlk okuma bekleniyor"])  # servis 10000 sn'lik, kart yeni
        self.oku(CALISIYOR)
        for gecen, metin in ((0, CALISIR), (120, CALISIR), (121, GECIKTI), (420, GECIKTI), (421, DURDU)):
            with self.subTest(gecen=gecen):
                self.an = 10000.0 + gecen
                self.assertEqual(self.son(), metin)
        self.assertEqual(self.calisma()[1], "Son başarılı okuma  7 dk önce")
        for ad, exc in HATALAR:
            with self.subTest(hata=repr(exc)):
                self.oku(exc)
                t0, metin = self.an, "Durum  " + durum.HATA[ad]
                self.assertEqual(self.son(), metin)
                self.an = t0 + 315
                self.assertEqual(self.son(), metin if ad in ("yetki", "hiz") else GECIKTI)
                self.an = t0 + 421
                self.assertEqual(self.son(), DURDU)
        self.oku(CALISIYOR)
        self.assertEqual(self.son(), CALISIR)  # basari eski hatayi siler

    def test_r05_durum_degerleri_ve_acilis(self):
        self.gonder()
        for s, d, metin in (("new", None, "Görev açılıyor"), ("claimed", None, "Görev açılıyor"), ("running", None, "Görev çalışıyor"),
                            ("resuming", "working", "Görev sürdürülüyor"), ("running", "finished", durum.YANIT),
                            ("running", "waiting_for_user", durum.YANIT), ("running", "yeni", durum.YANIT), ("exit", None, durum.YANIT),
                            ("suspended", "inactivity", durum.YANIT), (None, None, durum.YANIT)):
            with self.subTest(status=s, detail=d):
                self.oku(cevap(s, d))
                self.assertEqual(self.son(), "Durum  " + metin)
        durum.KAYIT.clear()  # servis yeniden acildi, kart eski: ilk tarama henuz okumadi
        self.duvar = time.time() + 1000
        for gecen, metin in ((60, "Durum  İlk okuma bekleniyor"), (121, GECIKTI), (421, DURDU)):
            with patch.object(durum, "ACILIS", self.an - gecen):
                self.assertEqual(self.son(), metin)
        kurtarma._izlenen(SID, None)  # izleyici yeni basladi
        self.assertEqual(self.son(), "Durum  İlk okuma bekleniyor")
        self.temiz()
        self.yarim("GEN-01", "SCHEDULED")
        self.assertEqual(self.calisma()[1:], ["Durum  Gönderim sonucu bekleniyor"])

    def test_r05_durdurma_ile_celismez(self):
        self.gonder()
        self.oku(CALISIYOR)
        bos = dict(durum="ulasilamadi", gonderildi=False, bitti=False)
        for stop, metin in ((None, CALISIR), (bos, CALISIR), (dict(bos, durum="suruyor"), "Durum  Durdurma sürüyor; ofisi kapatmayın"),
                            (dict(bos, durum="istek_kabul", gonderildi=True), "Durum  Durdurma satırına bakın"),
                            (dict(bos, durum="zaten_bitmis", bitti=True), "Durum  Durdurma satırına bakın")):
            with self.subTest(stop=stop):
                self.assertEqual(self.son(stop=stop), metin)
        self.an += 421
        self.assertEqual(self.son(stop=dict(bos, durum="suruyor")), "Durum  Durdurma sürüyor; ofisi kapatmayın")
        for ek in (dict(gonderildi=True), dict(bitti=True)):
            self.assertEqual(self.son(stop=dict(bos, durum="belirsiz", **ek)), "Durum  Okuma durdu; önce Durdurma satırına bakın")
        self.assertEqual(self.son(stop=bos), DURDU)
        durdur.SURUYOR.add(SID)  # gercek /pilot yolu stop alanini iletir
        yanit = self.istemci()(dict(task_id="GEN-01"))[1]
        self.assertEqual((yanit["stop"]["durum"], yanit["calisma"][2]), ("suruyor", "Durum  Durdurma sürüyor; ofisi kapatmayın"))

    def test_r06_yalniz_toplayici_okumasi_sayilir(self):
        self.gonder()
        self.oku(CALISIYOR)
        once, cagir = {k: dict(v) for k, v in durum.KAYIT.items()}, self.istemci()
        self.an += 50
        cagir(dict(task_id="GEN-01"))
        self.assertEqual(durum.KAYIT, once)
        self.surdur()
        once = {k: dict(v) for k, v in durum.KAYIT.items()}
        self.an += 50
        with patch.object(pilot, "detail", lambda task: pilot.api and dict(summary="x")):
            detay = cagir(dict(task_id="GEN-01", detail=True))
        inceleme = cagir(dict(task_id="GEN-01", review=True))
        self.assertEqual((detay, inceleme[0], "calisma" in inceleme[1]), ((200, {"summary": "x"}), 200, False))
        pilot.lookup("GEN-01")
        self.assertEqual(durum.KAYIT, once)

    def test_r07_sure(self):
        self.gonder()
        t0 = durum._zamanlar(*pilot.lookup("GEN-01")[:2])[0]
        for gecen, metin in ((5, "5 sn"), (59, "59 sn"), (60, "1 dk"), (3599, "59 dk"), (3600, "1 sa 0 dk"), (7384, "2 sa 3 dk"), (-5, "bilinmiyor")):
            with self.subTest(gecen=gecen):
                self.duvar = t0 + gecen
                satirlar = self.calisma()
                self.assertEqual(satirlar[0], "Süre  " + metin)
                self.assertEqual(satirlar[-1].startswith("Beklenenden uzun"), gecen > 3600)
        kart, hedef, _ = pilot.lookup("GEN-01")
        self.duvar = t0 + 5
        self.assertEqual(durum.satirlar(kart, dict(hedef, event_sha256="0" * 64))[0], "Süre  bilinmiyor")
        self.assertEqual(durum.satirlar(kart, None)[0], "Süre  bilinmiyor")
        ham = self.path.read_bytes()
        self.path.write_bytes(ham[:-1])
        self.assertEqual(durum.satirlar(kart, hedef)[0], "Süre  bilinmiyor")  # yarim son satir
        self.path.write_bytes(ham)
        asil = pilot.stream._now
        with patch.object(pilot.stream, "_now", lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0 + 600))):
            self.surdur((1, cevap("exit", None, None)))
        self.duvar = t0 + 90000
        self.assertEqual(self.calisma(), ["Süre  10 dk", "Durum  Çalışma durdu, sonuç karta alınamadı"])
        with patch.object(pilot.stream, "_now", lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0 + 80000))):
            self.kapat_ve_yeni_gorev("GEN-01", "terminated", SID)
        self.assertIs(pilot.stream._now, asil)
        self.assertEqual(self.calisma(), ["Süre  10 dk", "Durum  Oturum sonlandı kaydıyla kapatıldı"])  # kapanis aninda degil sonucta durur

    def test_r08_ek_maliyet_ve_yazma_yok(self):
        self.gonder()
        self.oku(CALISIYOR)
        cagir = self.istemci()
        once = (self.path.read_bytes(), self.path.stat().st_mtime_ns)
        okuma, asil = [], type(self.path).read_bytes
        def say(yol):
            okuma.append(yol.name)
            return asil(yol)
        with patch.object(durum.pilot.subprocess, "run", side_effect=AssertionError("surec")), patch.object(type(self.path), "read_bytes", say):
            kod, yanit = cagir(dict(task_id="GEN-01"))
        self.assertEqual((kod, len(yanit["calisma"]), okuma.count(self.path.name)), (200, 3, 1))
        self.assertEqual((self.path.read_bytes(), self.path.stat().st_mtime_ns), once)
        with patch.object(pilot, "locked", side_effect=AssertionError("kilit")):
            kart = dict(task_id="GEN-01", state="IN_PROGRESS", verification="pending", session_id=SID)
            self.assertEqual(durum.satirlar(kart, dict(event_sha256=yanit["event_sha256"]))[2], CALISIR)

    def test_r09_sinir_ve_es_zamanlilik(self):
        for n in range(65):
            self.oku(CALISIYOR, "%032x" % n)
        self.assertEqual((len(durum.KAYIT), "%032x" % 0 in durum.KAYIT, "%032x" % 64 in durum.KAYIT), (64, False, True))
        self.gonder(sid=SID_2)
        hata = []
        def yazar(i):
            try:
                for n in range(200):
                    self.oku(CALISIYOR, "%032x" % (i * 1000 + n))
                    durum._okuma(dict(session_id="%032x" % n), None, None)
            except Exception as exc:
                hata.append(exc)
        isler = [threading.Thread(target=yazar, args=(i,)) for i in range(8)]
        for t in isler: t.start()
        for t in isler: t.join(60)
        self.assertEqual((hata, len(durum.KAYIT), [t for t in isler if t.is_alive()]), ([], 64, []))

    def test_r10_acilista_bekleyen_ve_canli_gonderim(self):
        self.gonder()
        durum.KAYIT.clear()
        self.assertEqual(self.calisma()[1], "Son başarılı okuma  henüz yok")
        with patch.object(kurtarma, "threading") as t:  # bekci -> tara -> surdur: main() ile ayni yol
            kurtarma.baslat(CALISIYOR)
            hedef, args = t.Thread.call_args[1]["target"], t.Thread.call_args[1]["args"]
            with self.assertRaises(kur.Dur):
                hedef(*args, pause=lambda sn: (_ for _ in ()).throw(kur.Dur()), saat=lambda: 0.0)
            izleyici = t.Thread.call_args[1]
        self.assertIs(izleyici["target"], kurtarma.surdur)
        with self.assertRaises(kur.Dur):
            kurtarma.surdur(*izleyici["args"], pause=lambda sn: (_ for _ in ()).throw(kur.Dur()))
        self.assertEqual(self.calisma()[1:], ["Son başarılı okuma  0 sn önce", CALISIR])
        durum.KAYIT.clear()
        self.assertIs(self.is_.Thread.call_args[1]["target"], pilot._surdur)  # canli gonderim: _izle -> _surdur -> surdur
        with patch.object(kurtarma, "_dongu", lambda card, sid, ilk, fetch, pause, saat: fetch(session=sid)):
            pilot._surdur(pilot.card_for("GEN-01"), CALISIYOR)
        self.assertEqual(self.son(), CALISIR)

    def test_r11_esitleme_acik(self):
        self.gonder()
        with patch.object(sync, "enabled", return_value=True):
            kart, hedef, _ = (dict(task_id="GEN-01", state="IN_PROGRESS", verification="pending", session_id=SID), None, None)
            self.assertEqual(durum.satirlar(kart, hedef), ["Durum  Bulutta; bu bilgisayardan izlenemez"])
            self.assertEqual(len(durum.satirlar(dict(kart, state="ON_HOLD", verification="builder_stopped"), hedef)), 2)


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DurumTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_pilot_durum")
    raise SystemExit(0 if result.wasSuccessful() else 1)
