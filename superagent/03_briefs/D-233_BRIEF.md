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
- office_pairing.py olcum (pre-change): SESSION_SECONDS=1800, sessions yalniz bellek; restart'ta sessions
  dict'i kaybolur -> 401 (mevcut kodda `sed -n '25,55p' tools/office_pairing.py` origin/master'da, exit 0).
- office_control.py:83 open_office #pair akisi mevcut (`grep -n "pair=" tools/office_control.py` exit 0);
  konsol launch() fragment'ten redeem eder — soguk acilis bu karardan once de calisiyordu, eksik parca
  yalniz servis-restart dayanikliligi.
- Tehdit analizi T1-T5 TASARIM maddelerine islendi (at-rest HMAC, wall-clock, atomik yazma, fail-closed).

## DONDURULMUS
tools/office_pilot.py, tools/office_pilot_cloud.py, tools/office_pilot_sync.py, .github/workflows/*

## TRAP LISTESI
T1..T6 okundu. INC-01..10 okundu. TRAP-T5: pay birak.

## TASARIM
1. Session store: token_dir()/pairing_sessions.store — .json uzantisi YOK (kapanis-proof envanteri *.json tarar, karisma olmaz); posix 0600, windows ACL gap beyanli.
2. At-rest yalniz HMAC(token, "session-store:"+session_id) -> expiry_wallclock saklanir; ham session id
   ASLA diske yazilmaz (T1: store calinirsa oturum sahteciligi uretilemez).
3. expiry wall-clock (time.time) — monotonic reboot'ta sifirlanir, persist icin uygun degil (T5).
4. Yukleme: servis baslarken store okunur; corrupt/tamper -> fail-closed bos baslat, log'a icerik yazilmaz.
   Yazma: atomik (tmp+replace), her redeem'de.
5. Sliding idle 28800 sn + mutlak ust sinir CAP 7 gun (FULL_SECURE O-3 girdisiyle REVIZE — ilk tasarim
   sabit 28800 idi, reviewer itirazi objektif olarak daha guclu: calinan oturum icin pencere ayni,
   unutulmus idle oturumlar hizli olur, konsol 5 sn poll ile aktif kullanimi surdurur). SESSION_SECONDS
   kaldirildi; davranis degisikligi beyani: konsol acikken oturum CAP'e kadar yasar.
   Yazma amplifikasyonu onlemi: sliding kayitlari SAVE_THROTTLE=60 sn ile diske duser (redeem her zaman yazar).
6. Sayfa yenileme KAPSAM DISI: sessionStorage'a turev koymak operator karari gerektirir (REDDEDILENLER).
7. Mevcut tek-kullanim/30sn ticket disiplini AYNEN kalir.

## LIMIT + HEDEF
- tools/office_pairing.py: limit <=230, hedef <=210
- tools/test_pairing_store.py: limit <=200 (yeni)
- scripts/ci_regression.txt: limit <=40
- scripts/ci_verify.sh/ps1: limit <=135
- bu brief: <=90; rapor <=90; review json <=200; qa json <=30

## DURUM
FULL_SECURE on-inceleme tamamlandi (yuksek 0); uygulama bu brief revizyonuyla birlikte ayni dalda.
O-2 genel gate tasarimi konusu — D-233 kapsami disinda, ayri karar. O-1/D-3 bu revizyonla kapatildi.

## ARTEFAKT LISTESI
1. tools/office_pairing.py — persist store.
2. tools/test_pairing_store.py — yeni testler.
3. scripts/ci_regression.txt — regression satiri.
4. scripts/ci_verify.sh, scripts/ci_verify.ps1 — test wiring.
5. superagent/03_briefs/D-233_BRIEF.md, D-233_REPORT.md, D-233_allowlist.json, D-233_INDEPENDENT_REVIEW.md.
6. superagent/04_docs_memory_context/qa_reports/D-233.json, D-233-review.json.
7. superagent/00_charter/DECISION_LOG.md — karar satiri.
8. scripts/office_verifier_d233.ps1 — d139 kopyasi.

## SELF-TEST LISTESI (uygulanan, test_pairing_store.py 9/9)
R1: redeem -> store'da HMAC index var, ham session id dosyada YOK.
R2: restart simulasyonu -> eski session active + authorize gecer.
R3: corrupt/yanlis-schema store -> fail-closed bos, servis cokmez.
R4: expired session restart'ta da reddedilir.
R5: store dosyasi izni 0600 (posix; windows ACL gap beyanli).
R6: sliding expiry uzatir ama CAP'i asamaz; CAP+1'de oturum olur.
R7: toplu iptal — store dosyasi silinirse restart'ta hicbir oturum yasamaz.
R8: SAVE_THROTTLE — ardisik sliding yazimlari 60 sn icinde diske dusmez.
R9: sliding expiry restart'ta korunur.
R10: mevcut office_pairing self-test 24/24 regression + authorize challenge/approval semantigi degismedi.

## CAPABILITY GAPS
- [CAPABILITY_GAP: sayfa_yenileme_kapsam_disi] — sessionStorage turevi operator karari bekliyor.
- windows ACL dogrulamasi yalniz CI windows job'unda olculur (linux VM).

## REDDEDILENLER
- Sayfa yenileme dayanikliligi (sessionStorage): ham-token-yasagi metni turevleri kapsiyor mu belirsiz —
  operator karari olmadan tarayici deposuna hicbir credential yazilmaz.
- Sabit expiry (ilk tasarim): FULL_SECURE O-3 itiraziyla sliding+cap lehine birakildi.
- Sayfa yenileme dayanikliligi: yukaridaki operator-karari gerekcesiyle.

## CIKTI
yollar + satir + SHA256 + self-test + QA + TRAP raporu; verify/commit/denetim yapilmadi beyani.
