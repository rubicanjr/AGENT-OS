# D-233 BRIEF — kalici pairing oturumlari (madde 4 tek-tik baglanti)

## KARAR ID
D-233 · pairing oturumlari servis restart'inda kalici; madde 4 kabul olcutune ilk dilim.

## ROL
ARCHITECT+BUILDER (otonom mod, §1b). Guvenlik-kontrol duzlemi: tam brief + FULL_SECURE zorunlu.

## HEDEF
Roadmap madde 4: "Windows kisayolundan soguk acilis ve servis yeniden baslatma sonrasi Bridge ve konsol
otomatik baglanir." Soguk acilis zaten calisiyor (pair-ticket akisi olculdu); eksik parca servis-restart
dayanikliligi. Bu karar: pairing oturumlari diske kalici (HMAC-indexed store), boylece restart oturumu
oldurmez; tarayici tarafi hic degismez (JS bellegindeki session id restart'tan etkilenmez).

## KANIT
- office_pairing.py olcum: SESSION_SECONDS=1800, sessions yalniz bellek; restart = key rotasyonu degil
  (key=control token, kalici) ama sessions dict'i kaybolur -> 401.
- office_control.py:83 open_office #pair akisi mevcut; konsol launch() fragment'ten redeem eder.
- Analiz: ~/gece/d233/analiz.md (tehdit yuzeyi T1-T5).

## DONDURULMUS
tools/office_pilot.py, tools/office_pilot_cloud.py, tools/office_pilot_sync.py, .github/workflows/*

## TRAP LISTESI
T1..T6 okundu. INC-01..10 okundu. TRAP-T5: pay birak.

## TASARIM
1. Session store: token_dir()/pairing_sessions.json — token ile ayni ACL disiplini (0600/_win_acl).
2. At-rest yalniz HMAC(token, "session-store:"+session_id) -> expiry_wallclock saklanir; ham session id
   ASLA diske yazilmaz (T1: store calinirsa oturum sahteciligi uretilemez).
3. expiry wall-clock (time.time) — monotonic reboot'ta sifirlanir, persist icin uygun degil (T5).
4. Yukleme: servis baslarken store okunur; corrupt/tamper -> fail-closed bos baslat, log'a icerik yazilmaz.
   Yazma: atomik (tmp+replace), her redeem'de.
5. Sliding renewal YOK; expiry sabit. SESSION_SECONDS 1800 -> 28800 (8 saat calisma gunu) —
   davranis degisikligi beyani: idle oturum daha uzun yasar; karsiligi restart+gunluk surtunmesizlik.
   (FULL_SECURE girdisi: alternatif sliding renewal reddedildi — aktif-poll ile sonsuz uzama
   denetlenebilirligi zayiflatir.)
6. Sayfa yenileme KAPSAM DISI: sessionStorage'a turev koymak operator karari gerektirir (REDDEDILENLER).
7. Mevcut tek-kullanim/30sn ticket disiplini AYNEN kalir.

## LIMIT + HEDEF
- tools/office_pairing.py: limit <=230, hedef <=210
- tools/test_pairing_store.py: limit <=200 (yeni)
- scripts/ci_regression.txt: limit <=40
- scripts/ci_verify.sh/ps1: limit <=135
- bu brief: <=90; rapor <=90; review json <=200; qa json <=30

## ARTEFAKT LISTESI
1. tools/office_pairing.py — persist store.
2. tools/test_pairing_store.py — yeni testler.
3. scripts/ci_regression.txt — regression satiri.
4. scripts/ci_verify.sh, scripts/ci_verify.ps1 — test wiring.
5. superagent/03_briefs/D-233_BRIEF.md, D-233_REPORT.md, D-233_allowlist.json, D-233_INDEPENDENT_REVIEW.md.
6. superagent/04_docs_memory_context/qa_reports/D-233.json, D-233-review.json.
7. superagent/00_charter/DECISION_LOG.md — karar satiri.
8. scripts/office_verifier_d233.ps1 — d139 kopyasi.

## SELF-TEST LISTESI
R1: redeem -> store'da HMAC index var, ham session id dosyada YOK.
R2: Pairing() restart simulasyonu (yeni instance, ayni key+store) -> eski session active.
R3: corrupt store -> fail-closed bos, servis cokmez.
R4: expired session restart'ta da reddedilir.
R5: store dosyasi izni 0600 (posix) — windows ACL yalniz CI windows job'unda.
R6: mevcut pairing self-test 24/24 regression.
R7: authorize akisi degismedi (onay challenge/approval semantigi).

## CAPABILITY GAPS
- [CAPABILITY_GAP: sayfa_yenileme_kapsam_disi] — sessionStorage turevi operator karari bekliyor.
- windows ACL dogrulamasi yalniz CI windows job'unda olculur (linux VM).

## REDDEDILENLER
- Sayfa yenileme dayanikliligi (sessionStorage): ham-token-yasagi metni turevleri kapsiyor mu belirsiz —
  operator karari olmadan tarayici deposuna hicbir credential yazilmaz.
- Sliding renewal: denetlenebilirlik gerekcesiyle (yukarida).

## CIKTI
yollar + satir + SHA256 + self-test + QA + TRAP raporu; verify/commit/denetim yapilmadi beyani.
