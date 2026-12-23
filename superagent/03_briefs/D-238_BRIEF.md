# D-238 BRIEF — API hata yanitlarina yapisal next_step + hint

## KARAR ID
D-238

## ROL
ARCHITECT+BUILDER: devin (otonom mod, §1b) · VERIFIER: GitHub Actions · COMMITTER: operator

## HEDEF
office_control.py HTTP hata yanitlarina sabit-tablodan `next_step` + `hint` alanlari eklemek.
Operator kisitlari (2026-12-22, birebir): next_step yalniz yonlendirme — ajani otomatik yeniden
denemeye, yazma islemine veya onay atlamaya yoneltmesin; hint icinde token, eslestirme ayrintisi
veya hassas ic durum bulunmasin; ilk kapsamda mevcut HTTP kodlari ve error degerleri korunur.
Gerekce: AX incelemesi (AX_INCELEME_RAPORU.md) — API, ajanin kullanabildigi tek programatik yuzey
ve hata yanitlari ciplak; "sonraki adimi soyle" ilkesinin en dogrudan ihlali.

## KANIT
- Hata envanteri: 30 sabit + git_*_failed dinamik aile (tam tarama olcumu; ilk taslak 26 eksikti) (tablo: D238_UYGULAMA_TASLAK.md; unauthorized, pairing_failed,
  ticket_*, bad_json, bad_task_id, closure_conflict, approval_expired, pilot_busy, intent_failed,
  timeout, git_%s_failed dinamik, emit alan hatalari vb.)
- Istemci uyumu (koddan): konsol call() jenerik parse, yalniz isimli alanlari okur — ek alan guvenli;
  self-test'te tam-govde esitligi karsilastirmasi YOK (status + tekil alan)
- Hedef self-test sayisi: mevcut 33 + yeni en az 4 kabul testi

## DONDURULMUS
Degisemez: HTTP kodlari, error degerleri, basari yanitlari, token/cors/path guvenlik kontrolleri.
Korunan yol: office_control.py (ci_protected_paths.txt) — FULL_SECURE pre-review ZORUNLU.

## TRAP LISTESI
T1 (yetenek uydurma), T3 (olcum-before-iddia), T6 (builder kendi olcumunu PASS sayamaz),
T8 (gizli deger sizintisi — hint icinde token/hassas durum YASAK), T10 (davranis degisikligi
sizintisi — basari yollari ve korunan kontroller bayt-ayni).

## LIMIT + HEDEF
office_control.py: 616 -> limit 700 (pay: 84-26=58 satir net buyume icin)
verifier: sablon bayt-esit kopya.

## ARTEFAKT LISTESI (tek tek sayili)
1. tools/office_control.py — ERROR_GUIDANCE sabit tablosu + _err yardimcisi + hata noktalarinin
   cevrilmesi + self-test cebine kabul testleri
2. scripts/office_verifier_d238.ps1 — sablon kopyasi
3. superagent/03_briefs/D-238_allowlist.json
4. D-238_REPORT.md, qa_reports/D-238.json, review artefaktlari

## SELF-TEST LISTESI
1. Bilinen her error icin yanit next_step+hint iceriyor; HTTP kodu ve error degeri korunuyor
2. Mevcut istemci: ayni hata yanitini islemeye devam ediyor (regresyon: error alani bit-bit)
3. Yeni istemci: hata sonrasi dogru adimi anlayabiliyor (ornegin pairing_failed icin yeni bilet
   gerektigini next_step'ten okuyor)
4. next_step metinlerinde yasak yonlendirme yok: hicbir metin "yeniden dene", "tekrar gonder",
   "onayla", "yaz" eylem cagrisi icermiyor (self-test kelime taramasi)
5. hint icinde token/hassas durum yok (metin taramasi: control.token, ticket degeri, path sizintisi)

## FULL_SECURE
Korunan yol — uygulama oncesi bagimsiz ikinci-goz incelemesi kosulacak (deepseek reviewbot):
tehdit listesi + kabul testleri onceden. Sonuc bu brief'e islenir.
