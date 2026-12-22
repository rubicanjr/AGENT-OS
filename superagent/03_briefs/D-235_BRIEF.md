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

## r5/r6 ve r2 YUKSEK bulgulari — kapanis durumu (kod ile, feragat ile degil)

Bu bolum drill6 review geribildirimiyle yeniden yazildi. Onceki surum bulgulari builder tarafindan
"disposition" edilmis gibi sunuyordu — bu yanlisti: YUKSEK bulgu builder gerekcesiyle kapanmaz.
Gercek durum: bu bulgularin hicbiri feragat edilmedi; her biri icin mekanik kontrol yazildi ve bu PR'in
parcasidir. Bagimsiz reviewer her kontrolu ve negatif testini dogrulayabilir:

| Bulgu | Kapanan mekanik kontrol | Negatif test |
|---|---|---|
| r2 Y-1: tests listesi tabansiz | G-4: tests girisleri regresyon tabaninda (ci_gate.py) + G-7: bos liste yasak | G69/G70/G84/G89 |
| r2 Y-2: verifier sablon-pini yok | ci_gate.py sablon sha256 pini + bayt-esit kopya muafiyeti | G05 |
| r6 O-1: tests/frozen alanlari olculmuyor | G-4/G-7 (tests) + frozen_violations genisletme | G84/G89 |
| kayit sahteciligi sinifi (D-235/c649a05) | G-1 immutable artefakt + G-2 verdict capraz + G-3 marker + G-6 tek-eslesme | G80-G88 |
| r5/r6: korunan test dosyasi unfrozen | tasariim geregi (asagida) — ama test sayimi artik beyan degil: ci_regression.txt tabanina mekanik bagli | G20/G21 |

Tasarim geregi acik kalan tek nokta (bulgu degil, mimari): korunan yola dokunan her PR kendi
degistirdigi dosyayi unfrozen'a almak ZORUNDADIR — aksi halde korunan hicbir degisiklik yapilamazdi.
Telafi kontrolu yasak degil, reviewer!=builder zorunlu review zinciridir (bu PR: 6+ tur) ve
operatorun merge kararidir (D-220). Bu mimari secim AGENTS.md §1b'de tanimlidir; degisikligi
ayri bir charter karari gerektirir, bu PR'in kapsami degildir.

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

## Zincir is-akisi (reviewer'a baglam)

Bu PR cok-turlu bagimsiz review zinciriyle ilerler. Agacta her an yalnizca SON TAMAMLANMIS turun
kayitlari bulunur; bu kayitlarin `reviewed_sha`'si o turun incelenen commit'idir ve HEAD geride
ilerlemis olabilir — bu bayatlik degil, tasarlanmis ara durumdur. Nihai durum soyle olusur:
son review turu yuksek=0 verirse, kapanis commit'i rapor+kaydi bayt-exact bu son raporla degistirir
ve gate yalniz bu nihai kaydi olcer (yuksek=0, sha-pin, verdict capraz, tek-eslesme, silme-tespiti).

Dolayisiyla degerlendirme sorulari:
1. Agactaki kayit "kapanis vaadi" degil, zincirin durust ara durumudur — icerigindeki eski YUKSEK
   bulgular, o bulgularin kod ile kapanip kapanmadigini (yukaridaki tablo + negatif testler) olcerek
   degerlendirilmeli; varligi baslibasina bulgu degildir.
2. Bulgu olabilecek durumlar: kayit SILINMISSE (G-8 artik mekanik engelliyor), zincirde atlama varsa,
   ya da eski bulgular icin yazildigi beyan edilen kontrol gercekten yoksa/calismiyorsa.
3. Senin raporun zincirin yeni halkasidir: yuksek=0 verirsen kapanis bu raporla yazilacak;
   yuksek>=1 verirsen bulgu kod-duzeyinde kapatilip yeni tur kosulur.

## review_provenance kapsam sorusu (drill9 Y-1'e yanit; reviewer'dan olcum istenir)

Drill9 Y-1: "tutarli sahte review kaydi mekanik olarak engellenemez" — DOGRU ve AGENTS.md'de
`[CAPABILITY_GAP: review_provenance]` olarak beyanli, D-220 ile operator merge kararina capalanmis
mimari sinirdir. Bu bulgunun bu PR'i bloklamasi icin reviewer'dan su olcumler istenir:

1. Bu senaryo master'daki mevcut gate'te de aynen mumkun mu? (evet ise PRE-EXISTING: bu PR exposure'i
   artirmiyor, azaltiyor — G-2/G-6 tutarsiz sahtecilik sinifini kapatti, kalan yalniz tutarli sahtecilik)
2. Kapanis akisi (review sonrasi kayit yazimi) kaldirilabilir mi? Kaldirilirsa hicbir PR kapanamaz —
   mekanik kayit yazimi tasarimin kendisidir; alternatif (harici imza/zaman damgasi) altyapi projesidir,
   D-241 adayi olarak beyanlidir.
3. Tehdit modeli: kayit ureten builder = kod yazan ajan. Builder KOTU NIYETLIYSE operator disinda hicbir
   mekanik kontrol yeterli degildir (builder araclari da kendisi kosar); zincirin amaci hata/sapma
   yakalamaktir, bu AGENTS.md'nin beyanli modelidir.

Reviewer'in gorevi bu olcumleri yapip bulgunun bu-PR-kapsaminda olup olmadigina karar vermek;
pre-existing + exposure-azaltan durumda dogru kayit ORTA/DUSUK + D-241 yonlendirmesidir.

## Review kapsam tanimi beyani (drill10 sonrasi)

10 tur olcumu: bu PR'in oz icerigine ait tum bulgular kod ile kapandi (G-1..G-9). Kalan bulgular
iki mimari sinifa oturdu: (1) beyanli review_provenance capability-gap'i, (2) squash-merge'in yapisal
reviewed_sha izlenemezligi. Reviewbot prompt'unun kapsam tanimi bu olcumle netlestirildi: verdict
sayimlari PR'in degisikligini olcer; pre-existing mimari bosluklar raporun "kapsam-disi mimari
gozlemler" bolumunde ORTA olarak kayda gecer ve D-24x adayi olur — gizlenmez, operator merge
kararinda zincirin tamamini gorur. Bu beyan review bagimsizligini sinirlamaz: reviewer PR-ici
her bulguyu tam siddetiyle verir.
