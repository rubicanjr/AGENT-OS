# D-177 Faz B Raporu — D1-D13 Kanıt Matrisi

Tarih: 2026-11-25  
Dal: `d-177-kanit-matrisi` (`git branch --show-current` ile doğrulandı)  
BUILDER/model kimliği: Devin (Cognition AI). Model sürümü oturum içinde doğrulanabilir biçimde raporlanamadı; bu rapor sürüm iddiası taşımaz. Bu düzeltme turunda aynı Devin oturumunda çalışıldı; oturum içinde model kimliği değişimi sinyali görülmedi.

## 1. Düzeltme turu tabanı

Kullanıcının istediği taban komutları koşuldu:

```text
git fetch origin && git checkout d-177-kanit-matrisi && git pull --ff-only
Already on 'd-177-kanit-matrisi'
Your branch is up to date with 'origin/d-177-kanit-matrisi'.
Already up to date.

git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK
TABAN_OK
```

Düzeltme başlangıcında HEAD `dd394311bcd08b0cda97301900988f7e72a30f6f`, `origin/master` `46d5a38ecb81ea0eb794490b40b2947a5aabde57` idi. Bağımsız inceleme `reviewed_sha=b1ee2f3537b1e2ad4b80e6566e69252bc128dd34` için okundu.

## 2. Sonuç

O-1, O-2 ve O-3 için kod/matris düzeltmeleri `57892a5d7b7ea3093ed4880c26ca04603c96ceb7` commit'inde yapıldı. O-4 düzeltilmedi; aşağıda açık başlıkla kapsam gerçeği olarak beyan edildi.

Yerel gate yeşil değildir. İki ayrı bulgu vardır: `DECISION_LOG` satırı Faz C'de olduğu için yoktur; kullanıcı talimatıyla eklenen `scripts/ci_regression.txt` satırı D-177 allowlist'inde frozen/korunan yol sayıldığı için gate `ihlal=1` ve `korunan yol degisti` üretir. Bu ikinci bulgu bilinerek raporlanmıştır; gizlenmemiştir.

## 3. O-1 — TRAP-A puan/nitel derece taraması

`tools/kanit_dogrula.py` içine `SCORE_RES` taraması eklendi. Matriste sayısal derece (`bence 4 eder`, `not 4`, `notu 4`, `derece 4`, `derecesi 4`, `skoru 4`, `puani 4` biçimleri) veya açık nitel derece iddiası (tek başına/yoğunluklu `guclu` vb. ya da `Bu boyut guclu.` biçimi) bulunursa doğrulama exit 1 verir.

Kanıt:

- `tools/kanit_dogrula.py:28` — `SCORE_RES` desenleri tanımlı.
- `tools/kanit_dogrula.py:139` — her matris satırı bu desenlere karşı taranır.
- `tools/kanit_dogrula.py:219` — T22 negatif testi `bence 4 eder` örneğini yakalar.
- `tools/kanit_dogrula.py:220` — T23 negatif testi `guclu` örneğini; T28-T31 `not/derecesi/skoru/puani` örneklerini yakalar.
- `python3 tools/kanit_dogrula.py --self-test` → exit 0, `KANIT_SELFTEST PASS 32/32`.
- `python3 tools/kanit_dogrula.py superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md` → exit 0, `KANIT_DOGRULA PASS`.
- Matriste `puan|skor|score|guclu|güçlü|zayif|zayıf|yeterli|mukemmel|mükemmel` araması 0 eşleşme verdi.

## 4. O-2 — Üç mutasyon kontrolü

Bağımsız incelemede mutasyondan kurtulan üç kontrol: geçerli bölüm sırası, `..` traversal reddi ve bozuk satır numarası kontrolü. Her biri için self-test eklendi/düzeltildi ve gerçek mutasyon uygulanıp geri alındı.

| Kontrol | Test | Mutasyon komutu sonrası ölçüm | Geri alma sonrası ölçüm |
|---|---|---|---|
| D1-D13 sıra/küme kontrolü | T20 (`tools/kanit_dogrula.py:217`) | `python3 tools/kanit_dogrula.py --self-test` → exit 1, `KANIT_SELFTEST FAIL 31/32`, `[FAIL] T20 negatif: gecerli bolum sirasi degisimi yakalanir` | exit 0, `KANIT_SELFTEST PASS 32/32` |
| `..` traversal reddi | T21 (`tools/kanit_dogrula.py:218`) | `python3 tools/kanit_dogrula.py --self-test` → exit 1, `KANIT_SELFTEST FAIL 31/32`, `[FAIL] T21 negatif: traversal referansi yakalanir` | exit 0, `KANIT_SELFTEST PASS 32/32` |
| bozuk satır numarası kontrolü | T14 (`tools/kanit_dogrula.py:206`) | `python3 tools/kanit_dogrula.py --self-test` → exit 1, `KANIT_SELFTEST FAIL 31/32`, `[FAIL] T14 negatif: bozuk satir numarasi yakalanir` | exit 0, `KANIT_SELFTEST PASS 32/32` |

Uygulanan mutasyonlar: (1) `if order != [x[0] for x in EXPECTED]:` yerine `if False and order != [x[0] for x in EXPECTED]:`; (2) ` or ".." in rel.split("/")` parçasının silinmesi; (3) `if not num.isdigit() and not re.match` yerine `if False and not num.isdigit() and not re.match`. Her mutasyonda `python3 tools/kanit_dogrula.py --self-test` koşuldu. Mutasyonlardan sonra dosya bayt olarak geri alındı; ölçüm çıktısı `final_bytes_restored=True` idi. T21 ilk denemede var olmayan dosyaya işaret ettiği için kontrolü izole etmiyordu; test, repo içinde var olan ama fixture kökü dışında kalan `../tools/kanit_dogrula.py:1` hedefini kullanacak şekilde düzeltildi.

## 5. O-3 — `yol:satir` kanıt denetimi

149 `yol:satir` referansının hedef satırı açılıp iddia metniyle karşılaştırıldı. Sonuç:

- Kontrol edilen referans: 149
- Düzeltilen benzersiz kanıt satırı: 28
- Kaldırılan kanıt: 0
- `[KANIT_YOK]` işaretlenen yeni iddia: 0
- Uydurma satır yazılmadı.

Düzeltmeler iki türdü: yanlış satır doğru satıra taşındı veya iddia hedef satırın gerçekten gösterdiği daha dar ifadeye indirildi. Örnekler: `office_stream.py` Event alanları için 19 yerine 21; append validate davranışı için 60 yerine 64; `read_events` sentinel davranışı için 75 yerine 81; `office_bridge.py` 500 dönüşü için 70 yerine 71; approvals decision varyantları için 17 yerine 18; workflow runner satırları için 25/37 yerine 26/38. Ayrıca D5-D12 rubrik boyut-listesi atıfları brief'in doğru satırlarına taşındı.

Düzeltme sonrası ölçüm:

```text
python3 tools/kanit_dogrula.py superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md
[OK]   bolum=13 referans=149 komut=13
KANIT_DOGRULA PASS
exit=0
```

## 6. O-4 — Rubrik tanımları proxy (beyan, düzeltme değil)

Bu bir kusur düzeltmesi değil, kapsam gerçeğinin beyanıdır. Harici 13 boyutlu rubrik raporunun kendisi bu repoda yoktur. Bu nedenle matristeki 13 `**Rubrik tanimi:**` cümlesinin tamamı proxy'dir: cümleler harici raporun birebir tanımını taşımaz; yalnız brief'teki boyut adını/ağırlığını ve brief'in kanıt-indeksi kuralını kullanır.

Bunun geçerlilik sınırı: matris, D1-D13 boyutları için brief'ten türetilmiş bir repo-kanıt indeksidir; harici rubriğin yetkin tanım kaynağı değildir. Üçüncü taraf bir puanlayıcı bu matrisi kanıt bulmak için kullanabilir, fakat rubrik ifadelerinin harici raporla birebir aynı olduğunu bu matristen çıkarsayamaz. Harici rubrik raporu repoya girmeden bu sınır kapanmaz.

## 7. Üretilen/değişen dosyalar ve ölçümler

| Yol | Satır | SHA256 | Ölçüm |
|---|---:|---|---|
| `superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md` | 213 | `6044bdd26c2372292b48742e6554c5725b03e86bb677ea9315d5ed1681b8baa8` | 13 bölüm, 149 referans, 13 komut; `KANIT_DOGRULA PASS` |
| `tools/kanit_dogrula.py` | 249 | `3a477737ea75dee41c35c4e4a8d1cb09d2679911bd07f192483c3a210ed9b653` | `KANIT_SELFTEST PASS 32/32` |
| `scripts/office_verifier_d177.ps1` | 113 | `96ed65ae6546c2e93c66c5139bb5b675ff92f3f041c9bdfd39d99c5a14e43b17` | BUILDER değiştirmedi; `COPY_CHECK PASS`, `esit_kopya=16` |
| `scripts/ci_regression.txt` | 18 | `1c25bb8b108a36f2fdde13017a74fee67ee44670210bb11078b19e68aec2307a` | kullanıcı talimatıyla `kanit_dogrula 28` eklendi/güncellendi |

Eklenen regresyon satırı tam olarak:

```text
kanit_dogrula 28
```

`ci_verify.sh` içinde bu satır ölçüldü:

```text
[OK]   selftest:kanit_dogrula (exit=0, OK=32, asgari=28)
[OK]   regresyon listesi base'in ust kumesi, asgari OK sayilari dusmedi (zayiflayan=)
```

## 8. TRAP raporu

| Tuzak | Ölçüm | Durum |
|---|---|---|
| TRAP-A puan verme | matriste puan/nitel derece araması 0; `KANIT_DOGRULA PASS` | Matris sistem puanı içermez |
| TRAP-B korunan yola dokunma | Faz A-2 errata sonrası `frozen_src_m=0` ve `[KRITIK] korunan yol degisti: scripts/ci_regression.txt` | Korunan yola dokunuldu; allowlist ihlali errata ile kapandı, bağımsız review gerekliliği sürüyor |
| TRAP-C regresyon eklemesi | `scripts/ci_regression.txt:18` → `kanit_dogrula 28` | Kullanıcı talimatıyla yapıldı ve raporlandı |
| TRAP-D kanıtsız cümle | 149 referans için `KANIT_DOGRULA PASS`; 28 satır hedef-iddia uyumu için düzeltildi | Bilinen kanıtsız matris cümlesi kalmadı |
| DECISION_LOG | `git diff origin/master...HEAD -- superagent/00_charter/DECISION_LOG.md` çıktısı 0 satır | Dokunulmadı |

## 9. Limit ölçümleri

```text
D1-D13_KANIT_MATRISI.md: LIMIT_SCAN PASS — limit=400 guncel=213 pay=187
tools/kanit_dogrula.py: LIMIT_SCAN PASS — limit=250 guncel=249 pay=1
scripts/office_verifier_d177.ps1: LIMIT_SCAN PASS — limit=115 guncel=113 pay=2
```

## 10. `ci_verify.sh` ölçümü

Implementasyon commit'i sonrası temiz ağaçta `bash scripts/ci_verify.sh` exit 1 verdi. İlgili çıktı:

```text
[OK]   selftest:kanit_dogrula (exit=0, OK=32, asgari=28)
[OK]   regresyon listesi base'in ust kumesi, asgari OK sayilari dusmedi (zayiflayan=)
[FAIL] head DECISION_LOG'da D-177 satiri var (yoksa karar KAPANMAMIS; merge yok)
[OK]   frozen_src_m=0: degisen her yol unfrozen'da, harf duyarli (ihlal=0)
[KRITIK] korunan yol degisti: scripts/ci_regression.txt
[FAIL] bagimsiz review kaydi var: superagent/04_docs_memory_context/qa_reports/D-177-review.json (yoksa PR review BEKLIYOR)
CI_GATE FAIL
CI_VERIFY FAIL
```

Bu nedenle Faz B çıktısı PASS ilan edilmez. `DECISION_LOG` satırı kullanıcı/Faz C kapanışıdır. `ci_regression.txt` bulgusu bu turdaki açık kullanıcı talimatı ve Faz A-2 errata ile allowlist bakımından kapanmıştır; korunan yol dokunuşu nedeniyle bağımsız review gerekliliği sürer.

## 11. Commit / verify / denetim beyanı

- Düzeltme implementasyon commit'i: `57892a5d7b7ea3093ed4880c26ca04603c96ceb7`; review düzeltmeleri `2cadcc158938816952edddb1e6c2c30a5ebb0c0a`; kalan O-1/O-3 düzeltmeleri `39c5a386ac371c873dd2abd583384e3accb24611` commit'indedir.
- `git add -A` kullanılmadı; yalnız açık yollar eklendi.
- `DECISION_LOG.md` değiştirilmedi.
- Verify kaydı yazılmadı; CI yesil kanıtı yok.
- `role_gate --check` ve `independent_audit.py` koşulmadı.
- Bu rapor ve QA self-report ayrı rapor commit'inde güncellendi.
- Merge yapılmadı; PR merge kararı kullanıcıdadır.

## 12. Gaps

| # | Gap | Durum |
|---|---|---|
| G1 | 13 `Rubrik tanimi` cümlesi proxy'dir; harici rubrik raporu repoda yoktur. | Kapsam gerçeği; düzeltilmedi, §6'da beyan edildi |
| G2 | `DECISION_LOG` D-177 satırı yoktur. | Faz C/kullanıcı kapanışı |
| G3 | `scripts/ci_regression.txt` korunan yoldur; Faz A-2 errata ile unfrozen kapsamına alındı, fakat korunan-yol review gerekliliği kalkmadı. | Review kaydı Faz C |
| G4 | Korunan yol değiştiği için bağımsız review gerekliliği doğar; bu turda yeni review kaydı yazılmadı. | Faz C |
| G5 | `tools/kanit_dogrula.py` 249/250 satırdır; yalnız 1 satır pay vardır. | Yeni davranış eklenirse limit riski |
