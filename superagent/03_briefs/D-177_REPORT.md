# D-177 Faz B Raporu — D1-D13 Kanıt Matrisi

Tarih: 2026-11-25  
Dal: `d-177-kanit-matrisi` (`git branch --show-current` ile doğrulandı)  
BUILDER/model kimliği: Devin (Cognition AI). Brief BUILDER rolünü `devin` (SWE-2.1) olarak atar; bu oturumda aynı Devin oturumunda çalışıldı, model değişimi sinyali görülmedi.  
Başlangıç base ölçümü: `origin/master = 9f0ceee9b636076ff2f96c3e6abac38942d353b9`; Faz A ucu `7f20d5c905ddac159c0d75b85fd74482e9fcbe48`. Kullanıcı sonra D-175 kapanışlı master’ı (`46d5a38ecb81ea0eb794490b40b2947a5aabde57`) `b1ee2f3537b1e2ad4b80e6566e69252bc128dd34` merge commit’iyle dala aldı.

## 1. Sonuç

Faz B çıktıları yazıldı: 13 boyutun tamamı için kanıt matrisi ve salt-okur doğrulayıcı. Matris sistem puanı içermez; her boyutta doğrulanabilir referans ve açık `YOK` maddesi vardır.

Yerel `ci_verify.sh` yeşil değildir; tek somut gate bulgusu base ile aynı şekilde `head DECISION_LOG'da D-177 satiri var` kontrolünün FAIL olmasıdır. Bu kayıt Faz C/kullanıcı kapanış kaydıdır; Faz B'de `DECISION_LOG.md`'ye dokunulmadı.

## 2. Üretilen dosyalar ve ölçümler

| Yol | Satır | SHA256 | Ölçüm |
|---|---:|---|---|
| `superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md` | 213 | `9c8bcd1b64dc441ffeea2da960333d9b9e530d4cb6f2eb4320f5d04bfeeae4d4` | `KANIT_DOGRULA PASS`; 13 bölüm, 149 `yol:satir` referansı, 13 komut satırı, 95 kanıt maddesi, 13 YOK maddesi |
| `tools/kanit_dogrula.py` | 243 | `64ee31561c30e072af4079e506726b91c206b3948ce24886586d82ceb2df2649` | `KANIT_SELFTEST PASS 20/20` |
| `scripts/office_verifier_d177.ps1` | 113 | `96ed65ae6546c2e93c66c5139bb5b675ff92f3f041c9bdfd39d99c5a14e43b17` | BUILDER değiştirmedi; `COPY_CHECK PASS`, bayt-eşit kopya sayısı 15 |

Implementasyon commit'leri:

1. `342a88d460c300929e2cc20339851a9639036d70` — matris + doğrulayıcı.
2. `5434d258351c9557e442d0e5ae54e107fd3addd4` — verifier kopya zinciri kanıtlarının matrise eklenmesi.
3. `10f0b98d7b8860ce8ae1b0ac101f41487f535d85` — review bulguları sonrası doğrulayıcıda alt başlık, atıf, bozuk satır numarası ve shell metakarakteri denetimlerinin sıkılaştırılması.
4. `cec265382f87bc692c858bf635c336b5e3b04330` — ikinci review turunda güvenli komut kalıbı, URL ayrımı, kimlikli test/CI atfı ve brief uyumlu Kanit/YOK kuralı.

Bu rapor ve QA dosyası sonraki ayrı rapor commit'indedir. Raporun kendi SHA256'sı içerik içinde kapalı biçimde yazılamaz; commit sonrası `git hash-object` ile doğrulanabilir.

## 3. Matris kapsamı

- Bölümler: D1-D13, beklenen sıra ve ağırlıklarla (`KANIT_DOGRULA PASS`).
- Kanıt maddesi: 95; `YOK` maddesi: 13.
- Referans sayısı: 149; hepsi mevcut repo dosyasında mevcut satır aralığına işaret ediyor.
- Komut sayısı: 13; doğrulayıcı bunların riskli kabuk metakarakteri içermediğini ve repo-içi güvenli Python kalıbına uyduğunu denetliyor.
- Test referansları: `ci_gate --self-test`, `office_verifier` kopya denetimi, limit taraması ve modül self-test çıktıları matriste komut/CI kanıtı olarak yer alıyor.
- `verifier_copy_check` şablon zinciri ayrıca D4 altında `scripts/verifier_copy_check.py:4` ve `scripts/verifier_copy_check.py:70` ile indekslendi.

## 4. Doğrulayıcı sözleşmesi

`tools/kanit_dogrula.py` şu ölçülen davranışlara sahiptir:

- stdlib dışı import yok; ağ, subprocess ve `os.environ` kullanımı yok.
- Dosyayı salt-okur okur; yazma API'si çağırmaz.
- `--self-test` çıkışı: `KANIT_SELFTEST PASS 20/20`.
- Geçerli matris çıkışı: `[OK] bolum=13 referans=149 komut=13` + `KANIT_DOGRULA PASS`.
- Eksik dosya, boş bölüm, `YOK` eksikliği/tekrarı, atıfsız kanıt maddesi, bozuk satır numarası, sıra/ağırlık bozulması, geçersiz `yol:satir`, shell metakarakterli/güvenli kalıp dışı komut ve puan ifadelerinde FAIL üretir; self-test bunları negatif senaryolarla ölçer.

## 5. TRAP raporu

| Tuzak | Ölçüm | Sonuç |
|---|---|---|
| TRAP-A puan verme | `grep -Ein 'puan|skor|score|[0-5][.,]?[0-9]*/5' D1-D13_KANIT_MATRISI.md | wc -l` çıktısı `0` | Matriste puan ifadesi yok |
| TRAP-B korunan yol | `git diff origin/master...HEAD -- superagent/00_charter` çıktısı 0 satır; `scripts/` altında yalnız izinli ve bayt-eşit `office_verifier_d177.ps1` değişikliği var | Korunan içerik değiştirilmedi |
| TRAP-C `ci_regression.txt` | `git diff origin/master...HEAD -- scripts/ci_regression.txt | wc -l` çıktısı `0` | Ekleme/değişiklik yok |
| TRAP-D kanıtsız cümle | `python3 tools/kanit_dogrula.py superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md` çıkışı `KANIT_DOGRULA PASS` | 149/149 satır referansı mevcut ve aralıkta |

Muğlak ifade ölçümü: `muhtemelen|buyuk olasilikla|benzer bir sey var|güçlü|zayıf` araması matriste `0` eşleşme verdi.

## 6. Limit ve bayt-eşitlik ölçümleri

```text
D1-D13_KANIT_MATRISI.md: LIMIT_SCAN PASS — limit=400 guncel=213 pay=187
tools/kanit_dogrula.py: LIMIT_SCAN PASS — limit=250 guncel=243 pay=7
scripts/office_verifier_d177.ps1: LIMIT_SCAN PASS — limit=115 guncel=113 pay=2
verifier_copy_check: COPY_CHECK PASS — sablon=office_verifier_d139.ps1 esit_kopya=15 kapsam_disi=10
```

`esit_kopya=15` bu dalda ölçülen değerdir; kapsam dışı sayılan eski verifier dosyaları karşılaştırma dışıdır.

## 7. Komut ölçümleri

```text
python3 tools/kanit_dogrula.py --self-test
KANIT_SELFTEST PASS 20/20

python3 tools/kanit_dogrula.py superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md
[OK]   bolum=13 referans=149 komut=13
KANIT_DOGRULA PASS
```

Matriste listelenen komutlar koşuldu; fail üreten tek kapsam dışı deneme argümanı olmadan çağrılan `limit_scan.py` kullanımıydı ve kullanım hatası üretmesi beklenen davranıştır. Doğru üç ayrı `limit_scan.py <yol>` çağrısı PASS verdi.

## 8. `ci_verify.sh` base karşılaştırması

Base için temiz kopya `/home/ubuntu/d177_basecheck` içinde `7f20d5c905ddac159c0d75b85fd74482e9fcbe48` ölçüldü. İlk denemede yerel scratch kopyada `origin/master` ref'i yoktu; bu ortam eksikliği giderildikten sonra ölçüm tekrarlandı.

Base FAIL imzası:

```text
[FAIL] head DECISION_LOG'da D-177 satiri var (yoksa karar KAPANMAMIS; merge yok)
CI_GATE FAIL
[FAIL] karar kapisi (yerel: origin/master...HEAD) (exit=1)
CI_VERIFY FAIL
```

Faz B implementasyon ucunda FAIL imzası aynıdır; `diff` çıktısı boştur. Yeni FAIL yoktur. `degisen dosyalar` sayımı implementasyon nedeniyle base'te 3, ilk Faz B ucunda 5 olarak değişti; bu beklenen sayısal fark dışında yeni bir regresyon bulgusu gözlenmedi. Kullanıcının master merge’inden sonra güncel `origin/master=46d5a38` ile yeniden koşuldu; dal güncel, değişen dosya sayısı 7, FAIL imzası yine yalnız yukarıdaki `DECISION_LOG` zinciridir.

FAIL'in nedeni: `DECISION_LOG.md` satırı ve kullanıcı/reviewer kapanış kayıtları Faz C'dedir. Faz B'de bu dosyalara yazılmadı.

## 9. Korunan yol ve allowlist durumu

Güncel `origin/master...HEAD` diff’indeki D-177 dosyaları:

```text
scripts/office_verifier_d177.ps1
superagent/03_briefs/D-177_BRIEF.md
superagent/03_briefs/D-177_allowlist.json
superagent/03_briefs/D-177_REPORT.md
superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md
superagent/04_docs_memory_context/qa_reports/D-177.json
tools/kanit_dogrula.py
```

İlk üç dosya Faz A/ARCHITECT durumudur; Faz B matris, doğrulayıcı, rapor ve QA self-report’u yazdı. `superagent/00_charter`, `office_events.jsonl`, `office3d`, `superagent/05_skills`, `.github/workflows/verify.yml` ve `scripts/ci_regression.txt` değişmedi. Gate çıktısı da `korunan yola dokunulmadi` dedi.

## 10. Gaps

| # | Gap | Durum |
|---|---|---|
| G1 | Harici 13 boyutlu rubrik raporunun kendisi bu repoda bulunamadı; aramada yalnız brief ve yeni matris eşleşti. Bu nedenle her `Rubrik tanimi` cümlesi harici raporun birebir tanımı değil, brief'teki boyut adı/ağırlığı ve kanıt-indeksi kuralına dayalı açık proxy'dir. | Açık sapma; kullanıcıdan harici rapor metni gelirse matris tanımları güncellenebilir |
| G2 | Yerel `ci_verify.sh` yeşil değil; tek gate bulgusu `DECISION_LOG` satırının olmamasıdır. | Faz C/kullanıcı kapanışı |
| G3 | `kanit_dogrula.py` kasıtlı olarak `scripts/ci_regression.txt`'e eklenmedi. | TRAP-C gereği; ayrı karar gerekir |
| G4 | `esit_kopya` bu dalda 15 ölçüldü; architect ön ölçümündeki 16 değeri bu ağaçta yeniden üretilemedi. | Beyan; sonraki gözlemde açıklanmalı |
| G5 | Bağımsız review/verify kaydı yok. | Korunan yol gate'i zorunlu review bulmadı; yine de hedeflenen ayrı Devin-session review Faz C'de yapılabilir |
| G6 | Komut doğrulaması güvenlik için yalnız repo-içi `python3 tools/...py` veya `python3 scripts/...py` (isteğe bağlı `--self-test`) kalıbını kabul eder; gelecekteki geçerli `git`/`node` kanıt komutları bu kalıba takılabilir. | Bilinçli fail-closed sınırlama; yeni komut türü gerekirse doğrulayıcıyla birlikte gözden geçirilmeli |

## 11. Commit / verify / denetim beyanı

- Commit: BUILDER yalnız kendi dalında iki implementasyon commit'i ve iki review-düzeltme commit'i yaptı; rapor/QA ayrı commit'lendi; `git add -A` kullanılmadı.
- Verify kaydı: yazılmadı; CI yesil kanıtı yok.
- `role_gate --check` ve `independent_audit.py`: koşulmadı.
- Bağımsız review: yapılmadı.
- Merge: BUILDER PR merge etmedi; kullanıcı `master`’ı bu dala alan `b1ee2f3` merge commit’ini yaptı. PR merge kararı kullanıcıdadır.

## 12. Faz C için kalanlar

1. Ayrı Devin oturumunda bağımsız review (hedeflenen pratik) ve gerekirse review kayıtları.
2. `DECISION_LOG.md` append-only D-177 satırı.
3. PR'da üç CI job'unun yeşillenmesi.
4. Merge kararı kullanıcıda.
