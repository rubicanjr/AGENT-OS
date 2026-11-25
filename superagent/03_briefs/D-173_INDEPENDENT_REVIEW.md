# D-173 BAGIMSIZ REVIEW — ASTAR_MOVER (gridPath mover'a bagli)

- **Karar:** D-173
- **Reviewer:** `claude` (ARCHITECT/VERIFIER) — **builder degil**
- **Builder:** `devin`
- **Incelenen SHA:** `10b27c3a916ae8b60739bbbc0bd86be2aaa7c6fc`
- **Taban (merge-base):** `630467a42044bb55328758016928357372edeace`
- **CI run:** 45598478313 (ubuntu PASS, windows PASS, gate FAIL = review-oncesi beklenen satirlar)
- **Tarih:** 2026-11-25
- **Karar:** **APPROVE** — yuksek 0, orta 4, dusuk 4

Bu review BUILDER'in raporuna DAYANMAZ: her sayi bagimsiz calisma agacinda yeniden olculmustur
(`git worktree` ile `10b27c3` detached). Olculmeyen her sey §6'da yazilidir.

---

## 1. Durma kosullari (brief §CIKTI)

| Kosul | Olcum | Sonuc |
|---|---|---|
| `scripts/office3d_harness.mjs` degisirse DUR (TRAP-D173-A) | `git diff --name-only 630467a..10b27c3 -- scripts/office3d_harness.mjs` -> **0 dosya** | TETIKLENMEDI |
| Mevcut 20 iddiadan biri kirilirsa DUR | Test dosyasi diff'inde **silinen satir = 0**, eklenen = 64; kosum `pass=33 fail=0` | TETIKLENMEDI |
| M12 `fallback === 0` saglanamazsa DUR | `M12 ... gecis=100 fallback=0 yollu=14` | TETIKLENMEDI |
| Limit asilirsa DUR | D-173 limitleri icinde; D-151 catismasi §R-D173-O-4 | TETIKLENMEDI (bkz. O-4) |
| `step` saf kalamiyorsa DUR | M10 (govdede `gridPath` yok) + M11 (kaynak taramasi) PASS; kendi okumam dogruluyor | TETIKLENMEDI |
| `ci_regression.txt`'e DOKUNMA | diff **0 dosya** | UYULDU |
| `DECISION_LOG`'a Faz B'de dokunma (G18) | diff **0 dosya** | UYULDU |

Hicbir durma kosulu tetiklenmedi.

## 2. Bagimsiz olcumler (bu makinede yeniden kosuldu)

| Olcum | BUILDER beyani | Benim olcumum | Uyum |
|---|---|---|---|
| `node scripts/office3d_astar_test.mjs` | 33/33 | **pass=33 fail=0 total=33** | EVET |
| M12 | gecis=100 fallback=0 yollu=14 | **gecis=100 fallback=0 yollu=14** | EVET |
| `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs` | 30/30, dosya degismedi | **pass=30 fail=0**, diff 0 | EVET |
| `python3 scripts/ci_gate.py --self-test` | 68/68 | **SELFTEST PASS (68/68)** | EVET |
| `python3 scripts/verifier_copy_check.py` | esit_kopya=13, PASS | **OZET ... esit_kopya=13 / COPY_CHECK PASS** | EVET |
| `node --check` (3 JS dosyasi) | PASS | **3/3 OK** | EVET |
| Satir sayilari | 193 / 258 / 229 / 113 | **193 / 258 / 229 / 113** | EVET |
| Degisen dosya sayisi | 8 | **8 (615 ekleme, 10 silme)** | EVET |

BUILDER'in bildirdigi hicbir sayi yanlis cikmadi.

## 3. Bagimsiz mutasyon testleri (testin gercekten yakaladigini olcer)

Her mutasyon `office3d_anim.js`'e uygulandi, test kosuldu, dosya geri yuklendi.
Uygulamanin gerceklestigi her seferinde ayrica dogrulandi (kalip sayimi + dosya farki) —
bos klasore bakip "gecti" demeyi onlemek icin.

| # | Mutasyon | Beklenen | Olculen |
|---|---|---|---|
| MUT-1 | `step`: `/ (m.dur \|\| WALK_S)` -> `/ WALK_S` | bir iddia kirilmali | **33/33 GECTI — YAKALANMADI** (bkz. R-D173-O-2) |
| MUT-2 | `setTarget` icinde `m.fallback = 0` | M8 kirilmali | M8 FAIL (`fallback=1`) — YAKALANDI |
| MUT-3 | ilk bacak gercek konum yerine hucre merkezi | M5 kirilmali | M5 FAIL — YAKALANDI |
| MUT-4 | `losClear` guard'i kaldir (hep A*) | M2 kirilmali | M2 FAIL (`dur=1.5366...`) — YAKALANDI |

4 mutasyonun 3'u yakalandi. MUT-1 bulgudur.

## 4. Tasarim degerlendirmesi

Dogru bulduklarim:

- **Regresyon guvenligi insaatla saglanmis.** `nav` opsiyonel; verilmezse `path` null, `dur = WALK_S` ve davranis D-173 oncesiyle birebir. `office3d_harness.mjs:75,79` `setTarget`'i iki argumanla cagirmaya devam ediyor — bu yuzden harness'in degismeden gecmesi tesadufi degil, tasarim sonucu.
- **Saflik korunmus.** Yol hesabi `setTarget`'ta, `step` yalniz hazir yolu ilerletiyor. M10 kaynak taramasiyla bunu kilitliyor.
- **Hiz sozlesmesi korunmus.** `dur = WALK_S * (L / duz)` — dolanma uzunsa sure uzuyor, yani yurume hizi sabit. Engel yoksa oran 1 -> `WALK_S` (regresyon yok).
- **Sessiz basarisizlik yok.** `gridPath` null dondugunde duz hatta dusuluyor ama `m.fallback` artiyor ve **hic sifirlanmiyor**; M7/M8 bunu kilitliyor.
- **Test tasarimi guclu.** A*'in dogrulugu bagimsiz BFS referansiyla (`bfsLen`, A* kodunu kullanmaz), bacak carpismasi ise `losClear`'i kullanmayan kesin slab testiyle (`segBox`) olculuyor. Dogrulayici, dogrulananin kodunu paylasmiyor.
- **M12 mid-walk retarget iceriyor** — yani yarim yurume sirasinda hedef degisimi de kapsamda; bu brief'in istediginden fazlasi.

## 5. BULGULAR

### YUKSEK: 0

### ORTA

**R-D173-O-1 — ARCHITECT hatasi (BENIM): brief'te olculmemis ve YANLIS olgu iddiasi**
`superagent/03_briefs/D-173_BRIEF.md:195` sunu yaziyor: *"Korunan yol: `office3d/**` korunan listede **degil**"*.
Olcum: `scripts/ci_protected_paths.txt` **satir 14 = `office3d/**`**. Iddia yanlis.
Brief'i yazan benim; bu satiri hafizadan yazdim, olcmedim — REVIEW.md §3'un ihlali.
**Hafifletici:** ayni cumle *"Zorunlu olmasa da bagimsiz review yapilacaktir"* diyor ve `ci_gate` listeyi
PR'dan degil **base'den** okuyor (`ci_gate.py:23` + `:397 trusted(root, base, PROTECTED)`), dolayisiyla
yanlis onculden hicbir yanlis sonuc uretilemezdi. Bu yuzden ORTA, YUKSEK degil.
**BUILDER dogru davrandi:** celiskiyi bildirdi, yorum yapmadi, kaynagi gosterdi.
**Kalici onlem:** brief'te gecen her "korunan listede var/yok" iddiasi, yazim aninda
`scripts/ci_protected_paths.txt` uzerinde satir numarasiyla olculecek ve satir numarasi brief'e yazilacak.

**R-D173-O-2 — `step`'in `m.dur`'u kullandigini hicbir iddia dogrulamiyor (bagimsiz bulgu)**
MUT-1: `step` icindeki `/ (m.dur || WALK_S)` ifadesi `/ WALK_S` yapildiginda **33/33 gecer**.
Sonuc: dolanma yolu sabit 1.2 saniyede katedilir, yani mover dolanirken hizlanir — §4'te ovdugum
"hiz sabit" sozlesmesi sessizce kirilir. M4 yalniz `setTarget`'in hesapladigi `m.dur` degerini
dogruluyor; o degerin `step` tarafindan **tuketildigini** olcen iddia yok.
**Oneri:** yol kosan bir hareket icin tick sayisini kilitleyen tek iddia —
or. `M1`'in duz-hat `runOut(m) === 24` esleniginin yol hali: `runOut(m3) === Math.ceil(24 * m3.dur / A.WALK_S)`.
**ANCAK bu D-173'te uygulanamaz (olculdu):** `scripts/office3d_astar_test.mjs` 229/230 satir, pay 1.
Tek satirlik bir `chk(...)` eklemek dosyayi 230/230 yapar -> pay 0, INC-06 "PAY BIRAK" ihlali;
limit artisi = supersession = yeni karar. Bu yuzden O-2 **D-174'e devredilir**, D-173'u bloke etmez.
Reviewer notu: bu oneriyi once "D-173 kapsaminda" diye yazdim, limiti olcmeden; olcup duzelttim (O-1 ile ayni hata sinifi).

**R-D173-O-3 — Test, uretim izgarasinin KOPYASINI tutuyor; baglayan iddia yok**
`scripts/office3d_astar_test.mjs:109-111` `SLOTS`, `G` ve `PARTS` degerlerini **elle kopyalanmis sabit**
olarak tasiyor; `office3d/office3d.js:106`'daki uretim degerleriyle esitligini dogrulayan hicbir iddia yok
(test yalniz `office3d_anim.js`'i `readFileSync` ile okuyor, `office3d.js`'i hic okumuyor).
Bugun degerler ayni — bunu elle karsilastirarak dogruladim (`SLOTS`, 3 bolme, `cols/rows/cell/x0/z0`;
ayrica `office3d.js:50` zemin 46x34 ile `115*0.4 = 46`, `85*0.4 = 34` tutarli).
**Risk:** `office3d.js:106`'daki izgara ya da engel listesi degisirse testler bayat sabitlerle yesil kalir
ve M12'nin `fallback === 0` garantisi uretimdeki davranisla ilgisiz hale gelir.
**Oneri:** testin `office3d.js`'ten bu literalleri okuyup kendi sabitleriyle esitligini iddia etmesi
(D-173 kapsami disi olabilir -> gap olarak beyan + sonraki karar).

**R-D173-O-4 — `limit_scan` bu yol icin KALICI FAIL donuyor; supersession beyanini PASS'a ceviren mekanizma yok**
Olcum:
```
[BILGI] yol=office3d/office3d_anim.js guncel_satir=193 taranan_allowlist=16
[FAIL] D-151_allowlist.json limit=160 guncel=193 ASIM=33
[OK]   D-173_allowlist.json limit=200 guncel=193 pay=7
LIMIT_SCAN FAIL
```
BUILDER bunu **dogru** ele aldi: rapor §1b'de limit_scan ciktisini aynen verip supersession beyan etti,
ve DECISION_LOG beyanini Faz C'ye birakti — brief'in `limits_note`'u tam olarak bunu istiyor.
**Ama:** merge sonrasi `limit_scan office3d/office3d_anim.js` kosan herkes, meshru sinirlari icindeki
bir dosya icin FAIL gorecek. `D-151_allowlist.json` kapali bir kararin artefakti ve `*_allowlist.json`
base'de korunan yol; duzeltmesi D-173'un kapsaminda degil.
**D-174 maddesi:** supersession'i makine-okunur hale getir (or. allowlist'te `supersedes: ["D-151"]`
alani ve `limit_scan`'in bunu DECISION_LOG'daki beyanla eslemesi).

### DUSUK

**R-D173-D-1 — Rapor §1b ve `qa_reports/D-173.json` son commit'ten onceki sayilari tasiyor.**
Rapor §1 tablosu guncel (193/200 pay 7) ama §1b hala `guncel=190 ASIM=30 pay=10` diyor;
`D-173.json` -> `"limit": {"puan": 5, "neden": "190/200 pay10, ..., 224/230 pay6..."}`.
Gercek: 193/200 pay 7 ve 229/230 pay 1. Rapor kendi icinde celisiyor. Olcum gap commit'inden once
alinmis ve yenilenmemis. Icerik yanlis degil, **bayat**.

**R-D173-D-2 — Engel haritasi sahnedeki mobilyanin alt kumesi; props icin beyan yok.**
`office3d.js:77-80` sahneye bitki x2, beyaz tahta, yuvarlak masa, tabure x2 ekliyor
(`furniture.props`). Nav engel listesi yalniz `deskRects(SLOTS)` + 3 bolme.
Sandalye icin `[CAPABILITY_GAP: sandalye_kismi_engel_degil]` beyani var (bu kararda eklendi, dogru);
props icin **hicbir beyan yok**. Pratik etki bugun dusuk — `targetFor` hedefleri slot cevresinde,
props uzakta (x=11.0, x=-12.8) — ama asimetri beyansiz.
**Oneri:** gap blogunda tek satir: engel haritasi = masalar + 3 bolme; props dahil degil.

**R-D173-D-3 — `office3d_astar_test.mjs` 229/230, pay 1 satir.**
INC-06 "teslimde olc, PAY BIRAK" bicimsel olarak saglaniyor ama bir sonraki tek satirlik ekleme
limiti asar. Bu kararda sorun degil; sonraki kararda limit artirimi (= supersession) gerekecek.

**R-D173-D-4 — `office3d.js:106` okunabilirligi dusuk.**
Tek satirda IIFE + `concat` + gomulu magic number'lar (`-3.2 / 3.2 / 4.6 / 15.6 / 0.06`,
`cols:115 rows:85 cell:0.4 x0:-23 z0:-17`). Degerleri `office3d.js:75-77`'deki `makePartition`
cagrilariyla ve `:50`'deki zeminle elle esledim — **tutarlilar**. Allowlist "YALNIZ satir 106" dedigi
icin bu bicim bilincli bir kisit sonucu; yine de borc olarak kayda geciyorum.

## 6. OLCMEDIKLERIM (durustluk beyani)

- **Tarayici gorsel dogrulama yapilmadi.** `office3d.js:106` gercek bir tarayicida hic kosmadi.
  `office3d.js` THREE'ye bagli; harness onu import etmiyor. Yani uretim nav'inin dogrulugu
  **hucresel esdegerlik ve elle sabit karsilastirmasiyla** kuruldu, kosumla degil (bkz. R-D173-O-3).
- `bash scripts/ci_verify.sh` tam kosumunu ben yapmadim; CI'in ubuntu/windows job'larinin
  PASS kaydina ve `ci_gate --self-test` 68/68 kendi kosumuma dayaniyorum.
- `gate` job'unun FAIL'i incelendi ve **beklenen** bulundu: eksik olan iki sey bu review kaydi
  (benim isim) ve DECISION_LOG satiri (Faz C, COMMITTER'in isi). Korunan-yol `[KRITIK]` satirlari
  FAIL degil, bagimsiz review'u **zorunlu kilan** satirlardir.
- Performans olculmedi: 9775 hucrelik izgarada A* her durum gecisinde kosuyor; kare suresine
  etkisi test edilmedi (M12'de 100 gecis sorunsuz tamamlandi, ama bu zamanlama olcumu degil).

## 7. KARAR

**APPROVE.** Yuksek bulgu yok. Durma kosullarinin hicbiri tetiklenmedi; mevcut 20 iddia yapisal olarak
dokunulmamis (diff'te silinen satir 0); harness, `ci_regression.txt` ve `DECISION_LOG` degismemis;
BUILDER'in bildirdigi her sayi bagimsiz kosumda dogrulandi.

Dort ORTA bulgunun **ucu D-173'un disinda** (O-1 benim brief hatam, O-3 ve O-4 altyapi borcu).
Yalnizca **O-2** bu kararin test kumesinde kapatilmasi onerilen bir eksik; tek iddia ekler.

**COMMITTER'a (Faz C):** DECISION_LOG satiri yazilirken §R-D173-O-4'teki
**D-151 (160) -> D-173 (200) limit supersession'i** beyan edilmelidir — brief'in `limits_note` kurali bunu zorunlu kiliyor.
