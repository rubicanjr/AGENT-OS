"""D-267/D-269 sozlesme testleri (S1-S11): konsoldan girilen anahtar bicimli deger reddedilir. Offline; butun degerler uydurma, calisirken birlestirilir."""
import http.client, json, os, sys, threading, unittest
from functools import partial
from unittest.mock import patch

import agent_runner
import compaction_policy
import office_bridge as bridge
import office_control as control
import office_pilot as pilot
import office_stream as stream
import privacy_log
import test_office_pilot as ortak
import test_pilot_kurtarma as kur
from test_pilot_kurtarma import BITTI, DURDU, cevap

K, UYDURMA = kur.KurtarmaTests, "Uydurma" + "0123456789"
SK, GH, AWS, SLACK = "sk-" + UYDURMA, "ghp_" + UYDURMA, "AKIA" + "UYDURMA012345", "xoxb-" + UYDURMA
KISA = (SK, GH, AWS, SLACK)  # emit alanlarinin bicim kurallarindan gecenler (en cok 24 karakter)
UZUN = KISA + ("Bearer " + UYDURMA, "postgres://ali:" + UYDURMA + "@localhost/db", "Server=a;Password=" + UYDURMA + ";",
               "https://hooks.slack.com/services/T0/B0/" + UYDURMA, "-----BEGIN PRIVATE " + "KEY-----\n" + UYDURMA)
METIN = "anahtar veya parola biçimli bir değer var"
TEMIZ = ("GEN-01", "GEN-UZUN_KIMLIK-0123", "D205-A1B2C3D4E5F6", "task-1a2b3c4d5e", "a" * 40, "0123456789abcdef" * 4, "devin-" + "0f" * 16,
         "tools/office_control.py", r"C:\Users\rubic\Projects\AGENT-OS-MAIN\office_events.jsonl", "/home/x/disk-usage12345.md", "chat_vazgec",
         "TRANSITION:WAITING_DECISION", "insan onayi (D-125 konsol)", "office console commit", "durdur-beyan-GEN-01-a", "write onayi reddedildi",
         "superagent/ altındaki her Markdown dosyasının satırlarını say; şifre ve token sözcüğü geçen satırları listele.",
         "Parola: nasıl değiştirilir? Token = oturum anahtarı demektir.", "https://github.com/rubicanjr/AGENT-OS/pull/113", "bas-konus, masa-ustu, risk-analizi")
# D-269: reddedilmesi gereken ad=deger yazimlari ve reddedilmemesi gereken duz metin
ADLI = ("api_key=" + UYDURMA, "password: " + UYDURMA, "parola = " + UYDURMA, "Şifre: " + UYDURMA, '{"client_secret": "%s"}' % UYDURMA,
        "https://h.example/x?token=" + UYDURMA + "&a=1", "DB_PASSWORD='" + UYDURMA + "'", "API anahtarı: " + UYDURMA)
DUZ = ('token sayısı: 1200', 'token=1200', 'token: 1.200.000', 'max_tokens=150000', 'tokens: 4096', 'token: 1200/gün', 'token_count=99999999', 'token: 128000 token',
       'Parola: nasıl değiştirilir?', 'Şifre: en az 8 karakter olmalı', 'şifre: gerekli değil', 'password: alanını forma ekle', 'Parola sıfırlama akışını 2 adıma indir',
       'token: oturum bitince silinir', 'secret: kelimesini belgede ara', 'password= yazımını reddet', 'token: 2026-12-24T17:13:00Z anında doldu',
       'token: GEN-20261224-0001 kartında geçiyor', 'şifre: 3. adımda sorulur', 'Api anahtarı: yok', 'şifre=boş bırakılırsa hata ver', 'secret: sha256 özeti tutulur',
       "Parola: ikinci faz Q2'de", 'parola politikası: min 12 karakter, 1 rakam', 'token: kart-kapanis akisi', 'private_key: repo dışında tutulur',
       'Parola: OFIS_AC ile gelir', 'Şifre: *** olarak göster', 'password: must be at least 12 characters', 'token: see section 3.2', 'api_key: read from env',
       'Explain why token = session key', 'password: argon2id', 'token: base64url encoded', 'access_key: optional', 'token: RS256 signed', 'the token: 2 of 3 passed',
       'private_key: PKCS8 format', 'token: http://localhost:8767/login', 'password=required', 'token: null', 'token: 24h', 'secret: k8s object',
       'api_key=[ENV:API_KEY]', 'token=<token>', 'api_key=<API_KEY_1>', 'password=${DB_PASS1}', 'token={{token1}}', 'api_key=your-api-key', 'token: xxxxxxxx',
       'password: "<sifre1>"', 'api_key="$API_KEY1"', 'api_key=YOUR_API_KEY_1', '{"token": "string"}', 'api_key=xxx-xxx-123', 'token: ********1234',
       'token=secrets.token_urlsafe(24)', 'make(token=self.key)', 'token=authToken', 'const token = req.headers.auth1;', 'password: str = None',
       'if token == expected1:', 'token=token2', "PASSWORD_RE = re.compile(r'x1')", 'password = input1[0]', 'token=args.token1', 'password: z.string().min(8)',
       "token = 'token'", 'api_key=API_KEY1', 'password=None', "token = r1.json()['token']", 'D205-A1B2C3D4E5F6',
       '9e90d16c9e90d16c9e90d16c9e90d16c9e90d16c9e90d16c9e90d16c9e90d16c', 'C:\\Users\\rubic\\x1\\token.md', 'https://github.com/o/r/pull/113?tab=files1',
       'commit 7bfe484: token testi', 'https://h.example/x?page_token=2&a=1', 'token: Windows-11 oturumundan ayrı', 'password: OneDrive klasöründe durmasın',
       'token: TEST-01 senaryosu', 'token: PR#114 içinde', "secret: GitHub Actions'ta tanımlı", 'desk-Setup2024', 'risk-Analizi2024x')


class GizliTests(unittest.TestCase):
    for ad in [a for a in dir(K) if not a.startswith(("test_", "__")) and a not in dir(unittest.TestCase)] + ["setUp"]:
        locals()[ad] = getattr(K, ad)
    del ad
    def http(self, govde, session=None):
        """Gercek HTTP: (kod, ham yanit)."""
        srv = control.make_server(0, token=self.pairing.key)
        srv.RequestHandlerClass.pairing = self.pairing
        is_ = threading.Thread(target=srv.serve_forever, args=(0.02,), daemon=True)
        is_.start()
        try:
            c = http.client.HTTPConnection("127.0.0.1", srv.server_address[1], timeout=60)
            c.request("POST", "/intent", json.dumps(govde), {"Origin": control.ORIGIN, "Content-Type": "application/json",
                                                             "X-Office-Session": session or self.session})
            r = c.getresponse()
            return r.status, r.read().decode("utf8")
        finally:
            c.close()
            srv.shutdown()
            srv.server_close()
            is_.join()
    def onayla(self, govde):
        """Iki asama da yapilir; ret ilk asamada gelirse o doner."""
        kod, ham = self.http(govde)
        yanit = json.loads(ham)
        return self.http(dict(govde, confirm=True, approval=yanit["approval"])) if yanit.get("needs_confirm") else (kod, ham)
    def gunluk(self):
        return self.path.read_bytes() if self.path.exists() else b""
    def yuzey(self):
        """Degerin gorunebilecegi yerler: gunluk, Bridge yanitlari, servis ciktisi, token dizini."""
        yol = str(self.path)
        return "".join([self.gunluk().decode("utf8"), *(json.dumps(bridge.payload(k, yol)) for k in ("events", "board", "waiting", "snapshot")),
                        self.stderr.getvalue(), *(p.read_text("utf8", "replace") for p in control.token_dir().rglob("*") if p.is_file())])
    def red(self, govde, deger):
        once = self.gunluk()
        kod, ham = self.onayla(govde)
        self.assertEqual((kod, json.loads(ham).get("error")), (400, "message_contains_secret"), ham.replace(deger, "<DEGER>"))
        self.assertIn(METIN, json.loads(ham).get("tail", ""))
        self.assertEqual(self.gunluk(), once)
        for metin in (ham, self.yuzey()):
            self.assertFalse(deger in metin or UYDURMA in metin)
    def emit(self, **ek):
        return dict(dict(kind="emit", decision_id="D-125", task_id="T1", role="BUILDER", action="olcum", status="OK", detail=""), **ek)

    def test_s1_emit_alanlari(self):
        for alan in ("task_id", "action", "detail"):
            for deger in KISA:
                with self.subTest(alan=alan, bicim=deger[:4]):
                    self.temiz()
                    self.red(self.emit(**{alan: deger}), deger)
    def test_s2_sohbet_ve_commit(self):
        with patch.object(control, "_sh", side_effect=AssertionError("alt surec")):
            for deger in UZUN:
                for govde in (dict(kind="commit", decision_id="D-125", message="ekle " + deger),
                              dict(kind="chat", decision_id="D-125", text="D-125 commit mesaj " + deger),
                              dict(kind="chat", decision_id="D-125", text="durum " + deger),
                              dict(kind="chat", decision_id="D-125", text="durum", task_id=deger)):
                    with self.subTest(kind=govde["kind"], bicim=deger[:4]):
                        self.temiz()
                        self.red(govde, deger)
    def test_s3_genel_gorev_saglayiciya_gitmez(self):
        def fetch(body=None, session=None):
            self.post += 1
            return dict(session_id=kur.SID)
        with patch.object(pilot, "submit_general", partial(pilot.submit_general, fetch=fetch)), patch.object(pilot, "_izle"):
            for deger in UZUN:
                with self.subTest(bicim=deger[:4]):
                    self.temiz()
                    self.red(ortak.intent("GEN-01", task_text="su degeri dene: " + deger, acu=1), deger)
                    self.assertEqual((self.post, list(self.root.glob("*.claim")), pilot.card_for("GEN-01")), (0, [], None))
            self.temiz()
            self.assertEqual((self.onayla(ortak.intent("GEN-01", task_text=TEMIZ[16], acu=1))[0], self.post), (200, 1))
    def test_s4_kapanis_kaniti(self):
        for deger in (SK, GH, AWS, SLACK):
            self.yeni()
            self.assertEqual(self.surdur(son=cevap("suspended", "user_request", None)), DURDU)
            govde = ortak.close_body("GEN-01", "terminated", kur.SID)
            govde.pop("summary_sha256", None)
            self.red(dict(govde, evidence_ref=deger), deger)
            self.assertEqual(self.karar(), DURDU)
            self.assertEqual(self.onayla(govde)[0], 200)
    def test_s5_onaydan_sonra_degisen_govde_ve_ic_ice_deger(self):
        temiz = self.emit()
        onay = json.loads(self.http(temiz)[1])["approval"]
        self.red(dict(temiz, detail=SK, confirm=True, approval=onay), SK)
        self.assertEqual(self.http(dict(temiz, confirm=True, approval=onay))[0], 409)  # ret bekleyen onayi da dusurur
        for deger in ([SK], {"a": [SK]}, {SK: 1}, [[["x", {"b": SK}]]]):
            self.assertTrue(control._gizli({"detail": deger}))
        for deger in (None, 7, True, [], {}, "", [1, None]):
            self.assertFalse(control._gizli({"detail": deger}))
    def test_s6_servisin_kendi_anahtarlari(self):
        for ad, deger in (("saglayici", "tanimsiz.bicim." + UYDURMA), ("kontrol", "Kontrol_" + UYDURMA)):
            with self.subTest(ad=ad), patch.dict(os.environ, {"DEVIN_API_KEY": deger if ad == "saglayici" else ""}), \
                    patch.object(control, "TOKEN", deger if ad == "kontrol" else ""):
                self.red(self.emit(detail="x " + deger), deger)
        with patch.dict(os.environ, {"DEVIN_API_KEY": "kisa"}):
            self.assertFalse(control._gizli({"detail": "kisa not"}))  # 8 karakterden kisa ayar metinle karisir
    def test_s7_yanlis_ret_yok(self):
        self.assertEqual([m for m in TEMIZ if control._gizli({"detail": m})], [])
        for alan, desen in (("task_id", control.TASK_RE), ("action", control.ACT_RE), ("detail", control.SAFE_RE)):
            for metin in TEMIZ:
                if desen.match(metin) and not (alan == "task_id" and metin.startswith(("GEN-", "D205-"))):
                    kod, ham = self.onayla(self.emit(**{alan: metin}))
                    self.assertEqual((kod, json.loads(ham).get("exit"), metin in self.gunluk().decode("utf8")), (200, 0, True), (alan, metin))
        self.assertFalse(control._gizli({"approval": SK, "detail_nonce": SK}))  # sunucunun rastgele degeri
        self.yeni()
        self.assertEqual(self.surdur(), BITTI)
    def test_s8_eski_gunluk_okunur_ve_degismez(self):
        stream.emit("D-125", SK, "BUILDER", "TRANSITION:IN_PROGRESS", "OK", GH, str(self.path))
        once = self.gunluk()
        self.assertIn(SK.encode(), once)
        olay = bridge.payload("events", str(self.path))
        self.assertEqual((len(olay), olay[0]["task_id"], stream.states(str(self.path))[SK]["state"]), (1, SK, "IN_PROGRESS"))
        self.assertEqual(self.onayla(self.emit(detail="yeni olay"))[0], 200)
        sonra = self.gunluk()
        self.assertTrue(sonra.startswith(once) and sonra.count(b"\n") > 1)
        self.assertEqual((sonra.count(SK.encode()), stream.read_events_safe(str(self.path))[1]), (1, None))
    def test_s9_ad_deger_reddedilir(self):
        self.temiz()
        self.red(self.emit(detail="password: " + UYDURMA), UYDURMA)  # emit bicim kurali "=" kabul etmez
        with patch.object(control, "_sh", side_effect=AssertionError("alt surec")), \
                patch.object(pilot, "submit_general", side_effect=AssertionError("saglayici")):
            for deger in ADLI:
                for govde in (dict(kind="chat", decision_id="D-125", text="durum " + deger), dict(kind="commit", decision_id="D-125", message="ekle " + deger),
                              ortak.intent("GEN-01", task_text="sunu dene: " + deger, acu=1)):
                    with self.subTest(kind=govde["kind"], bicim=deger[:9]):
                        self.temiz()
                        self.red(govde, deger)
    def test_s10_duz_metin_reddedilmez(self):
        self.assertEqual([m for m in DUZ if control._gizli({"task_text": m})], [])
        with patch.object(pilot, "submit_general", partial(pilot.submit_general, fetch=lambda body=None, session=None: dict(session_id=kur.SID))), patch.object(pilot, "_izle"):
            self.temiz()
            self.assertEqual(self.onayla(ortak.intent("GEN-01", task_text="desk-Setup2024 için rapor yaz. token sayısı: 1200. Parola: en az 8 karakter olmalı.", acu=1))[0], 200)
    def test_s11_diger_yollar_degismedi(self):
        for deger in ADLI:
            self.assertNotIn("credential_leak", agent_runner.guardrail_check(deger))
            self.assertEqual([compaction_policy.compress(x + " metin", allow_lossy=True, kind="log")["reason"] for x in (deger, SK)], ["no_reduction", "credential_present"])
            self.assertFalse(privacy_log.detect(deger)[1])


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit(2)
    result = unittest.TextTestRunner(stream=sys.stdout, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(GizliTests))
    if result.wasSuccessful() and not result.skipped and not result.expectedFailures and not result.unexpectedSuccesses:
        for _ in range(result.testsRun):
            print("[OK] test_gizli_girdi")
    raise SystemExit(0 if result.wasSuccessful() else 1)
