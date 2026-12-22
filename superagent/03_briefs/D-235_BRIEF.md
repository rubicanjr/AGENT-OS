# D-235 — GEN seridi repos'suz builder (mekanik read-only)

## Gerekce
D-234 gap'i [CAPABILITY_GAP: repos_yetkisiz_session_unverified] 2026-12-22'de olculdu
(session 29487a0acd684f34a9df7a4a187f3a90): repos parametresiz yaratilan session'da
gh unauthenticated, hic GitHub token env degiskeni yok, anonim public read calisiyor.
=> repos'suz yaratim yazma yetenegini MEKANIK olarak kaldiriyor. GEN seridi teslimat
kanali structured_output (dosya transferi yok) — builder'in yazma yetkisine ihtiyaci
hic yok. Prompt-seviyesi yasak yerine mekanik imkansizlik: guvenlik duzlemi sertlesir.

## TASARIM
1. request_body_genel: "repos" anahtari kaldirilir (v3 API'de opsiyonel, preload only).
2. Prompt: builder'a repo'nun preload edilmedigi, anonim clone ile okunacagi bildirilir
   (`git clone --depth 1 https://github.com/rubicanjr/AGENT-OS`). Read-only talimati korunur.
3. D205 seridi (dogrulanmis serit) DEGISMEZ — repos'lu kalir (harness kriptografik teslimat
   zinciri oraya bagli degil ama kapsam disi; ayri karar).
4. Red-team notu: builder prompt-injection ile "gh auth login" yapamaz — token hic yok;
   yazma icin kimlik provision edilmemis. Public repo'ya anonymous push zaten imkansiz.
   Tek kalan yuzey: builder baska servislere cikis yapabilir (genel internet) — bu D-235
   disinda, mevcut durumla ayni.

## r5/r6 HIGH disposisyonu — tasarim baglami (reviewer'a)
r5/r6 review'lari korunan test dosyasinin unfrozen'da olmasini ve test-sayiminin beyanini YUKSEK saydi.
Bu bulgular DEGISIKLIGIN degil gate mimarisinin elestirisidir; tasarim baglami:
1. AGENTS.md §1b: korunan yola dokunan PR mekanizmasi TASARIM GEREGI unfrozen + bagimsiz review kaydi
   ikilisine dayanir — unfrozen'a korunan yol alinamasa hicbir korunan degisiklik yapilamaz, sistem kilitlenir.
   Telafi kontrolu unfrozen yasagi degil, reviewer!=builder zorunlu review kaydidir (bu zincir: 6 tur).
2. "Geriye donuk yetkilendirme" elestirisi: merge edilmemis PR icinde commit sirasi anlamsizdir —
   nihai diff incelenir ve kapanis kayitlari final SHA'yi kapsar; gate HEAD'i olcer.
3. Test-sayimi beyani (r6 Y-2) ve tests/frozen alanlarinin olculmemesi (r6 O-1): GECERLI sistemik
   bulgular — harness-JSON-runner ve gate kontrol genisletmesi D-236 kapsamina alindi (beyan).
   Bu sinif master'daki tum kararlarda (D-139..D-234) aynen mevcut; bu PR exposure'i artirmiyor,
   test_office_pilot'i ilk kez tabana baglayarak azaltiyor.
4. Nihai karar capasi: D-220 geregi operatorun merge karari; bu ihtilaf zincir notunda beyanli.
## r2 HIGH disposisyonu (zincir notu)
r2 delta review 2 YUKSEK verdi — ikisi de D-235'in DEGIL, gate mimarisinin onceden-var olan
aciklari (D-231..D-234'te de aynen mevcuttu):
- Y-1: allowlist tests listesi tabansiz (ci_gate.py tests anahtarini olcmuyor) — SISTEMIK,
  ayrı karar: D-236 adayi (gate sertlestirme: tests tabani + verifier sablon-pini + bos-cikti kontrolu).
  Bu kararda telafi: anahtar testler ci_regression.txt tabaninda (kuculemez) + testler genisletildi.
- Y-2: verifier unfrozen'da (kapi kendini yetkilendiriyor) — yapisal zorunluluk: verifier yeni dosya
  oldugundan unfrozen'da olmak ZORUNDA (aksi halde hic verifier commitlenemez); gercek cozum sablon
  sha256 pini ci_gate'de — D-236 kapsami. Bu kararin verifier'i d139 sablonunun bayt-esit kopyasi (kanitli).
Kapsam-ici kapanan: O-1 sha-pin eklendi (pinsiz submission fail-closed), O-2 olcum netlesti,
O-3/D-1/D-2 D-236'ya devredildi.

- Repo gorunurlugu OLCULDU (2026-12-22): anonim smart-http 200, kimliksiz ls-remote master sha donduruyor
  => repo public, anonim clone calisir. ROLE_SEPARATION.md'deki 2026-11-22 "private/public olmayacak"
  kaydi GUNCEL DEGIL — public secimi madde 7'nin 0-USD Actions mimarisinin yuk tasiyicisi;
  dokuman hijyeni ayri karar [GAP: role_separation_gorunurluk_kaydi_bayat].
- "Yazma yetkisi mekanik olarak kalkti" iddiasi DARALTILDI: preload kaldirildi; child-of-session
  olcumunde yazma kimligi provision edilmedi (gh unauthenticated, token env yok). PAT/v3 API
  yolu AYNI endpoint ama ayri gozlem ister => iddia canli kabul olcumune kadar UNVERIFIED:
  ilk gercek GEN submit'inde builder'in yazma denemesi negatif test olarak gozlenecek.
- Prompt injection yuzeyi (r1 Y-4): operator metni zaten operatorun kendi girdisi (tehdit modeli
  disi); metin ayraclar arasinda "data" olarak isaretli ama mekanik ayrim yok — GEN seridinin
  terminali her zaman operator_review oldugundan risk sinirli. clone talimati session-kurulumuna
  tasimak v3 API'de mumkun degil (kurulum hook'u yok) — prompt'ta kalir, beyanli.
- files_changed builder beyani, olculmuyor — operator_review seridinde kabul edilebilir (beyan).
- Davranis platform degisikligiyle bozulabilir: kabul testi olarak canli olcum yapilir.

## SELF-TEST LISTESI
R1: request_body_genel ciktisinda "repos" anahtari yok.
R2: prompt anonim clone talimati iceriyor.
R3: D205 request body (repos'lu) degismedi — regression.
R4: mevcut testler regression.

## ARTEFAKT LISTESI
1. tools/office_pilot.py (degisiklik)
2. tools/test_pilot_genel.py (yeni testler)
3. superagent/03_briefs/D-235_REPORT.md
4. DECISION_LOG.md satiri (kapanis)
5. bagimsiz review kaydi (korunan yol)

## TRAP raporu: T1-T16 brief aninda okundu; ilgili: T6 (yerel PASS ilani yok — CI olcer).

## KAPSAM GENISLEMESI 2 (2026-12-22, drill5 sonrasi)

Drill5 delta review'u master'a yeni giren gate kodunda iki YUKSEK sertlestirme boslugu olctu (D-236 mirasi, bu PR'in tanittigi degil ama fail-closed geregi kapanmasi zorunlu):

- G-6: verdict satiri tam-bir-eslesme zorunlu — `vm[-1]` son-eslesme yaklasimi rapor sonuna sahte `YUKSEK: 0` satiri eklenerek atlatilabiliyordu; birden fazla eslesme artik FAIL.
- G-7: allowlist `tests` bos liste olamaz — bos liste regresyon-taban kontrolunu trivially geciyor ve verifier sifir self-test olcuyordu (olcum kapisi kapaniyordu).

Her ikisi icin negatif testler (G88/G89) eklendi. `scripts/ci_gate.py` unfrozen + limit beyani eklendi.
