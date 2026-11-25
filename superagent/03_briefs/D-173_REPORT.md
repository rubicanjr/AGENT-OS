# D-173 REPORT — ASTAR_MOVER (gridPath mover'a bagli)

Faz B BUILDER raporu. BUILDER kendi olcumunu PASS sayamaz: verify kaydi YALNIZ CI yesil kanitiyla yazilir.
Bu rapor yazildiginda **commit/verify/denetim YAPILMADI** (bu dosya ve QA disindaki kod commit'i kullanicinin/committer'in degil, PR surecindendir; bagimsiz review ve verify kaydi BUILDER tarafindan yazilmadi).

## 1. Artefakt olcumleri (Faz B)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---|---|---|---|
| `office3d/office3d_anim.js` | 193 | 200 | 7 | `db61d1e168ff26eccbf7df601a3fe0e87272b541f9f272080d1afbe27f6c168f` |
| `office3d/office3d.js` | 258 | 270 | 12 | `11f8cac792bd36537b77a33f521721061c7a2e966d5a76ee3797b7c138a4734c` |
| `scripts/office3d_astar_test.mjs` | 229 | 230 | 1 | `18b81176cdb1f42536473d8083821cfeca7ceef95b1120be6f11368bbbe0c601` |
| `scripts/office_verifier_d173.ps1` | 113 | 115 | 2 | `d7b00d03446538defcce4500e6a45a2e6b91bbab87c64dfbd9348819d72799d5` (ARCHITECT, DEGISMEDI) |

`office3d.js` diff'i tam olarak **1 satir** (`git diff --stat`: 1 insertion, 1 deletion — satir 106). Baska hicbir satira dokunulmadi.

## 1b. Limit supersession beyani (limit_scan ciktisi)

`office3d_anim.js` 148 -> 190 satir. D-173 limiti 200 (pay 10). Ancak **D-151_allowlist.json ayni yolu 160 ile limitliyor**:

```
[FAIL] D-151_allowlist.json limit=160 guncel=190 ASIM=30
[FAIL] D-151_allowlist.json limit=160 yeni_limit=200 SUPERSESSION beyani gerekli
[OK]   D-173_allowlist.json limit=200 guncel=190 pay=10
```

D-173 allowlist'i (ARCHITECT artefakti) 200 limitiyle yazilmis; bu raporla **D-151'in 160 limiti D-173'un 200 limitiyle supersede edilmis olarak beyan edilir** (INC-06 pay 10). DECISION_LOG beyani Faz C'de kullanicinindir. Diger uc yol icin baska limitleyen allowlist cakismasi yok (limit_scan PASS).

## 2. Test sayimlari (yerel olcum, PASS sayilmaz)

| Test | Sonuc |
|---|---|
| `node scripts/office3d_astar_test.mjs` | **33/33 PASS** (mevcut 20 iddia AYNEN + yeni M1..M13) |
| `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs` | **30/30 PASS — harness DOSYASINA DOKUNULMADI** (TRAP-D173-A) |
| `node --check office3d/*.js` (4 dosya ayri ayri) | PASS |
| `python3 scripts/verifier_copy_check.py` | COPY_CHECK PASS (esit_kopya=13) |
| `bash scripts/ci_verify.sh` | office3d_astar OK; FAIL yalniz beklenen: gate (DECISION_LOG Faz C) + kirli agac (commit oncesi yerel) |
| `python3 scripts/ci_gate.py --self-test` | 68/68 degismedi |
| `limit_scan` (4 yol) | office3d.js/astar_test/verifier PASS; anim icin bkz. §1b |
| journal SHA256 | `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c` — DEGISMEDI |

## 3. TRAP-D173-A..E raporu

- **TRAP-A (geriye donuk uyum):** Harness degistirilmeden 30/30. Ayrica diferansiyel olcum: eski anim.js vs yeni anim.js, **2 argumanli** `setTarget` ile 2000 rastgele hareket + 38 899 tick — x/z/fx/fz/tx/tz/t/heading/walked/pose/face alanlarinin HICBIRINDE fark yok (0), donus degerleri esit (0), `path` hep null, `dur == WALK_S`. Kanit: `/tmp/diff_test.mjs` ciktisi rapor aninda olculdu.
- **TRAP-B (step saf):** M10 — `step` govdesinde `gridPath` gecmiyor (kaynak taramasi). `step` yalniz hazir `m.path`/`m.plen`/`m.dur` uzerinde calisir; yol hesabi `setTarget`'ta.
- **TRAP-C (ilk/son bacak):** M5 — ilk bacak gercek konum (0.1, 4.05; hucre merkezi 0,4 degil). M6 — son bacak tam hedef (0.07, 2.0; merkez degil). NOT: ilk test seciminde (0, 4.0)->(0, 2.0) noktalari tesadufen hucre merkezine DENK GELIYORDU ve mutasyonu yakalayamiyordu; yakalandi, noktalar merkez-disi secildi (durustluk notu).
- **TRAP-D (determinizm):** M9 — ayni girdi 5 kosuda bayt-esit `m.path`.
- **TRAP-E (fallback sifirlanmaz):** M7 (ilk null -> 1) + M8 (ikinci null -> 2).

## 4. Mutasyon olcumu (negatif kanit; gecici kopya /tmp/mut)

| Mutasyon | Sonuc |
|---|---|
| Uclar hucre merkezine cekilirse | **M5 ve M6 kırılıyor** (31/33) |
| `m.fallback` her setTarget'ta sifirlanirsa | **M8 kırılıyor** (32/33) |
| Sure sabit WALK_S (oran yok) | **M4 kırılıyor** (32/33) |
| Yol takibi tamamen kapali | M3-M9 kırılıyor / test cokuyor (pass olamaz) |
| Eski kod (HEAD oncesi) + yeni testler | M1-M3 kırılıyor / test cokuyor (33 yerine 20 iddia vardi, yeniler HIC gecmez) |
| losClear zayif (n=1: ornekleme kaciriyor) | M3/M4/M5/M6/M9/M12 kırılıyor (pass olamaz) |

## 5. M12 kabul kriteri (H4)

Standart ofis yerlesimi, 5 rol x 20 durum gecisi (100 hareket; review sonrasi her gecis MID-WALK retarget ile kosuluyor): **toplam fallback = 0**, tumu tam hedefe variyor, 14 gecis yol takip etti, gerisi duz hat. `mover` fallback'i pratikte kullanilmiyor — kanitlandi.

## 6. Satir 106 nav dogrulamasi

Harness `office3d.js`'i import etmiyor; ayri olcum: satir 106'daki ifade cikarilip `SLOTS`+`A` ile degerlendirildi, `g` testin G'siyle ayni ve **85x115 = 9775 hucrenin tamaminda** `blocked` test nav'i ile birebir ayni (uyumsuz=0, mobilya-hucre=138).

## 6b. Bagimsiz bacak denetci (review ANALYSIS-2 duzeltmesi)

M3'un ilk surumu bacaklari `losClear` ile denetliyordu — uygulamayla AYNI ornekleyici: ornekler arasinda kalan kesisim testten de kacardi. Duzeltme: test artik bagimsiz ve KESIN bir denetci kullaniyor (`segBox` slab testi — segment vs hucre karesi, ornekleme YOK, hucre taramasi). Uygulamadaki `losClear` ise cell/4 orneklemede kaliyor (karar noktasi); bacak dogrulamasi artik ona bagli degil. Test dosyasi 229/230 (pay 1).

## 7. Yorum / sapma beyanlari

1. **LOS-duzeltme (line-of-sight) yorumu.** Brief M2 icin "engel yoksa sure WALK_S (oran 1)" buyuruyor; ham A* hucre-merkezi merdiveni engelsiz caprazda bile zigzag yapar ve orani 1'den buyuk cikarirdi. Bu yuzden `setTarget` once `losClear` ile duz hatti denetler: serbestse A* HIC kosulmaz, tek bacak duz hat (path null, oran 1). Engel varsa brief'in yazdigi hucre-merkezi bacak dizisi kullanilir (string-pulling YOK). Bu, M2'nin baglayici oran-1 kosulunu saglayan tek tutarli yorumdur; engel varken de daha kisa duz bacaklar ICIN ek gevsetme yapilmaz (konservatif).
2. **losClear ornekleme yaklasimi.** Segment cell/4 adimlarla orneklenir; hucre kosesine milimetrik degme teorik olarak kacabilir ama `rectBlocked` zaten hucre KARESI ortusmesine bakar — ornekleme + kare testi birlikte muhafazakar degil, yakin-kenar durumunda hucre serbest sayilabilir. Sonuc: yol hicbir zaman mobilya hucresinin ICINDEN gecmez iddiasi ornekleme hassasiyetiyle sinirlidir; M3 her bacagi ayni olcutle dogrular. Iyilestirme (supercover) sonraki karara birakildi.
3. **Ek alanlar.** H2 tablosunda olmayan `m.dur` (toplam sure) ve `m.plen` (yol uzunlugu) eklendi; H3'un sure olcegi `step`'in saf kalmasiyla ancak boyle saglaniyor. `losClear` disa acik (export) — M3 bacak dogrulamasi ve ileride hud icin; brief tanimlamiyordu.
4. **satir 106 nav'i her cagrida yeniden uretilir** (IIFE). Mikro maliyet; modul govdesine satir eklemek brief'in "baska satira dokunulmaz" kosulunu ihlal ederdi. Bolme dikdortgenleri `furniture`'dan okunamaz (`userData` satir 106 kapsami disi) -> test/harness ile ayni literaller tekrarlandi; `office3d.js:72-75` bolme olcumleri degisirse nav eskir — rapor beyani.
5. **fallback duz hatti engelden gecebilir** (bilincli, brief H4): hedef/baslangic mobilya icindeyse duz hat fallback mobilyadan gecer; sessiz degildir (sayac) ve bugunkunden kotu degildir.
6. **samePos no-op'ta nav yok sayilir** — mevcut sozlesme korundu (harness A8b).

## 8. CAPABILITY GAPS (DECISION_LOG'a gececek)

- `[CAPABILITY_GAP: office3d_regresyon_tabani_yok]` — kapatilmadi (`ci_verify.sh`/`ci_regression.txt` donmus); astar testi 33 iddia ama taban sayisi yok.
- `[CAPABILITY_GAP: bacak_dongusu_yok]` — acik, v3 adayi.
- `[CAPABILITY_GAP: idle_sway_wall_clock]` — acik, pozisyonu etkilemiyor.
- `[CAPABILITY_GAP: branch_protection_yok]` — acik.
- `[CAPABILITY_GAP: sandalye_kismi_engel_degil]` — kullanici karari 2026-11-25: sandalyeler engel haritasina GIRMEZ (IN_PROGRESS hedefi sandalyenin kendisi); rota sandalyeden gecebilir. Kismi engel/hedef ofseti sonraki karara birakildi. Kodda deklare (office3d_anim.js gap blogu).
- `[CAPABILITY_GAP: kilo_izin_politikasi_yok]` — acik (brief beyani).
- context-mode beyani brief'te oldugu gibi: kaldirildi, enjekte blok yok (BUILDER bu kararda olcmedi; brief olcumu tekrarlanir).

## 9. Olculmeyenler / sinirlar

- `office3d.js` degisikligi **tarayicida/harness disinda** kosulmadi: harness import etmiyor, viewer masaustunde acilmadi. Dogrulama: `node --check` + satir 106 nav hucresel esdegerlilik olcumu (§6). Gercek gorsel dogrulama kullanicinin.
- `losClear` kenar hassasiyeti (§7.2).
- `office_verifier_d173.ps1` yalniz CI windows job'unda parse+dry-run ile dogrulanir; BUILDER degistirmedi.
- ACU: oturum icinden olculemiyor (`[CAPABILITY_GAP: acu_olculemiyor]`).
- **Mid-walk retarget (review duzeltmesi).** Raporun ilk surumunde "diferansiyel test uygulamayi kapsiyor cunku `applyStatus` 2-arg cagiriyor" yaziyordu — YANLIS: `applyStatus` artik 3 argumanla (nav'li) cagiriyor. Duzeltme: M12 artik her geciste once baska bir hedefe 5 tick YARIM yuruyup sonra hedefe retarget ediyor (mid-walk retarget dahil 100 gecis, fallback = 0, 14 yollu). 2-arg diferansiyel olcum ayri ve hala gecerli (geriye donuk uyum icin).
