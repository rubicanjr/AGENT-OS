## Gerçek Durum (kanıta bağlı)

İncelenen ağaç: `2f958e03129194880c9d6deaabb8c663cb1baf84`, base `origin/master` = `bd3f0d5f2f4184438b4638d136c1c1e8d5886a2a`. Zorunlu üç komut da `exit=0` döndü; `git diff --check` çıktısı boş, `--stat` 8 dosya / 298 ekleme / 2 silme, `log -5` iki PR commit'ini (`5906b5e`, `2f958e0`) gösteriyor.

Kendi ölçümlerim (BUILDER raporundan bağımsız):

| Ölçüm | Komut / yöntem | Sonuç |
|---|---|---|
| Frozen ihlali | `python scripts/ci_gate.py --frozen-only --allowlist ... --base origin/master` | `FROZEN_VIOLATIONS=0`, exit 0 |
| Şablon kopyası | `python scripts/verifier_copy_check.py` | `COPY_CHECK PASS`, exit 0; d221 = d139 + yalnız `$did` 2 satır |
| Rapor SHA-256'ları | `git show HEAD:<yol>` + sha256 (6 dosya) | 6/6 raporla birebir eşit |
| Regresyon listesi | `git diff origin/master...HEAD -- scripts/ci_regression.txt` | yalnız `+2` satır; 21→23; hiçbir mevcut asgari değişmemiş |
| `office_pairing` | `--self-test` | exit 0, 24 `[OK]` |
| `test_agent_runner` | `--self-test` | sandbox'ta `PermissionError: tools/_d100_memory.md` (salt-okunur ortam; PR hatası değil) → CI davranışı **UNVERIFIED (koşulmadı)** |
| `test_office_pilot` + verifier `-DryRun` | `--self-test` / `-DryRun -BaseRef origin/master` | sandbox'ta multiprocessing/named-pipe kısıtıyla 20+ dk asıldı, durduruldu → **UNVERIFIED (koşulmadı)**; durdurma sonrası `git status` 0 satır, journal SHA değişmedi |
| Gate girdileri | `scripts/ci_gate.py:413-435`, base `ci_regression.txt` | taban = base ∪ `origin/master`; PR yalnız ekliyor, zayıflatmıyor |
| Kapanış kayıtları | diff + base `DECISION_LOG.md` | D-221 satırı, `D-221-verify.jsonl`, `D-221-review.json` yok → gate mevcut haliyle KIRMIZI (beklenen) |

### A) Tehdit listesi

| Tehdit | Yüzey (dosya:satır) | Mevcut önlem | Kalan risk |
|---|---|---|---|
| Kapı atlatma: ölçüm betiğini zayıflatma | `scripts/ci_verify.sh:27,51`, `scripts/ci_verify.ps1:59` | Değişiklikler yalnız ekleme; mevcut `chk`/`Sub` satırları aynen korunmuş; karar kapısı BASE `ci_gate.py` ile koşar | Ölçüm betiği PR'ın kendi sürümü — sistemik `ci_tanimi_pr_icinden` (yeni değil) |
| Regresyon tabanını düşürme | `scripts/ci_regression.txt:20-23` | `ci_gate.py:413-418` base ∪ trust üst-küme + modül başına asgari kontrolü; ölçüldü: yalnız `+2` | Yok (ölçüldü) |
| Dondurulmuş verifier şablonunda gizli sapma | `scripts/office_verifier_d221.ps1:8,11` | `verifier_copy_check` bayt-eşitlik + gate şablon karşılaştırması; `frozen-only=0` | Yok (ölçüldü) |
| Kullanıcı makinesinde istenmeyen kod / ağ / sır | `tools/test_office_pilot.py:60,76,233,109-112`; `tools/test_agent_runner.py:55-90` | Socket/HTTPS transport monkeypatch; `DEVIN_API_KEY` sahte/boş; sunucu `HOST=127.0.0.1:0` (`office_control.py:15,386-389`); testler yalnız CI'da | Testler `make_server` ile yerel port açıyor (loopback, rastgele token) — sır sızması yok |
| Kayıt sahteciliği / geçmiş yeniden yazma | PR diff'inde `DECISION_LOG`, `*-verify.jsonl`, `*-review.json`, `office_events.jsonl` yok | Gate append-only + journal yasağı + review SHA bağı | Sistemik `review_provenance` (PR bu riski artırmıyor) |
| Workflow / tedarik zinciri / secret | `.github/**` diff'te yok | `verify.yml`: `permissions: contents: read`, action SHA-pin (`checkout@08c6903...`) | Yok |
| Test kalıntısı | `tools/test_office_pilot.py:103,117`; `tools/test_agent_runner.py:39-42,91-93`; `.gitignore:19-22` | `TemporaryDirectory` + cleanup; journal SHA kontrolü; kirli ağaç → FAIL (fail-closed) | Kesilen koşuda `tools/_d100_*` veya `.d209-*/snapshot/...` izlenmemiş kalabilir (ağaç kirli → kırmızı, atlatma değil) |
| CI süresi | `scripts/ci_verify.ps1:59` + allowlist `tests` (dry-run) | Timeout'lar fail-closed; pilot Windows'ta iki kez koşar (Sub + verifier dry-run) | 10/15 dk timeout'a yaklaşma riski **[ESTIMATED]**, **UNVERIFIED (koşulmadı)** |

### B) Bulgular

**O-1 — ORTA — CI'da ana teslimatın ölçümü yok**
`scripts/ci_verify.sh:51`, `scripts/ci_verify.ps1:59`, `superagent/03_briefs/D-221_REPORT.md:36`, `D-221_BRIEF.md:57`.
Senaryo: PR'ın tek amacı `test_office_pilot`'u her CI koşusuna sokmak; ancak barındırılan runner'lar faturalama nedeniyle başlamadığı için bu satırlar hiçbir CI run'ında çalışmadı. Yerel iddia (20 test OK, 86–100 sn) benim ortamımda yeniden üretilemedi (sandbox kısıtı) → **UNVERIFIED (koşulmadı)**. `[CAPABILITY_GAP: ci_execution]` doğru beyan edilmiş, ancak telafi mekanizması yok; merge koşulu CI yeşili olduğundan bu haliyle merge edilemez (fail-closed, bu iyi).
Öneri: Faturalama engeli kalkınca aynı PR'da `ubuntu` + `windows` + `gate` yeşilini gör; `test_office_pilot` satırının log'da gerçekten koştuğunu (`selftest` çıktısı) run URL'siyle kayda bağla. O zamana kadar merge etme.

**D-1 — DÜŞÜK — Kesilen pilot koşusu repo kökünde izlenmemiş kalıntı bırakabilir**
`tools/test_office_pilot.py:103,117`; `.gitignore:19-22`.
Senaryo: `tempfile.TemporaryDirectory(dir=stream.ROOT, prefix=".d209-")` repo kökünde açılır; içine `snapshot/D-205_REPORT.md` ve `office3d/serve.py` kopyaları yazılır (`:117`, `sample()`). `.gitignore` yalnız `/.d209-?*/pilot.jsonl` ve `D205-*.claim` desenlerini kapsıyor; snapshot alt ağacı kapsam dışı. Kesme/sigkill halinde bu dosyalar izlenmemiş kalır; CI'da `calisma agaci temiz` kontrolü kırmızıya döner (atlatma yok), yerel çalıştırmada ise elle temizlik gerekir.
Öneri: Geçici dizini `%TEMP%`/`runner.temp` altında aç veya `.gitignore`'a `/.d209-*/` ekle; ayrıca `test_local_verifier_ignores_only_pilot_runtime`'ın izin verdiği muafiyet daraltılmalı.

**D-2 — DÜŞÜK — Rapor sayıları diff ile tutarsız**
`superagent/03_briefs/D-221_REPORT.md:44` ("yalnız 6 izinli yol") vs `git diff --stat` = 8 dosya; `:4` ("kod commit'i `5906b5e`") HEAD `2f958e0`. Etki güvenlik değil (report/QA kapanış yolu, allowlist'te), ama `/kanit iceriden` ilkesi ve T4 (ölçülmemiş sayı) açısından düzeltilmeli.
Öneri: "8/8 izinli yol; `5906b5e` kod + `2f958e0` kapanış" olarak düzelt.

**D-3 — DÜŞÜK — Asgari sayılar sıfır payla sabitlenmiş**
`scripts/ci_regression.txt:22-23` (`office_pairing 24`, `test_agent_runner 13`), `D-221_BRIEF.md:29` (T8).
Senaryo: Ölçülen tam sayı tabana yazılmış; platforma bağlı tek bir `[OK]` farkı (ör. Windows'ta atlanan test) CI'yı kalıcı kırmızıya çevirir. Güvenlik etkisi yok (düşüş yakalanır), ama INC-06 "PAY BIRAK" ile çelişir; `13` değerini ben doğrulayamadım → **UNVERIFIED (koşulmadı)**.
Öneri: Ubuntu+Windows ölçümü sonrası 1–2 pay bırak (`22`/`12`) ya da sayıyı CI'da ölçülen değerle gerekçelendir.

**D-4 — DÜŞÜK — `test_agent_runner` izlenen `tools/` dizinine yazıyor**
`tools/test_agent_runner.py:39-42,91-93`.
Senaryo: `_d100_memory.md` ve `_d100_agent_package.json` doğrudan `tools/` altında oluşturulup siliniyor. Kesme halinde izlenmemiş kalıntı; salt-okunur ortamda test hiç koşamıyor (benim ölçümümde tam olarak bu oldu). CI'da `git status` kontrolü yakalar (fail-closed) fakat testi kırılgan yapar.
Öneri: `tempfile.TemporaryDirectory()` kullan; dosyaları repo ağacına hiç yazma.

**D-5 — DÜŞÜK — Windows'ta pilot testi iki kez koşuyor, süre bütçesi ölçülmedi**
`scripts/ci_verify.ps1:59` (Sub) + `D-221_allowlist.json:42-47` (`test_office_pilot` verifier `tests` içinde → `-DryRun` tekrar koşar); `verify.yml` windows timeout 15 dk, ubuntu 10 dk.
Senaryo: Yerel 86–100 sn'lik test Windows'ta iki kez + spawn yüküyle timeout'a yaklaşabilir; aşılırsa job kırmızı olur (atlatma değil, merge gecikmesi). **UNVERIFIED (koşulmadı)**, süre **[ESTIMATED]**.
Öneri: `gate`/`ubuntu`/`windows` yeşil run sürelerini ölç; gerekiyorsa pilot testini verifier `tests` listesinden çıkarıp yalnız regresyonda tut.

### Sistemik (PR dışı)

- `[CAPABILITY_GAP: review_provenance]` (D-220, PR #72 ile kabul; kalıcı çözüm D-222/PR #75): BUILDER'ın `qa_reports/D-NNN-review.json` yazabilmesi ve kayıt kökeninin mekanik doğrulanamaması. **Bu PR riski artırmıyor**: diff'te review/verify/DECISION_LOG kaydı yok, `reviewed_sha` iddiası yok; gate bu PR'da review kaydı olmadığı için zaten kırmızı.
- `[CAPABILITY_GAP: ci_tanimi_pr_icinden]`: ölçüm betikleri (`ci_verify.*`) PR'ın sürümüdür. Bu PR `ci_verify.sh`/`.ps1`'e dokunuyor ama yalnız ekleme yapıyor; mevcut kontroller silinmemiş/zayıflatılmamış (ölçüldü).
- Dondurulmuş dosya/rename/harf-farkı atlatması aranmadı mı: `git diff --summary` yalnız 5 yeni dosya; rename/silme yok; `frozen-only=0`.

### C) Sonuç

YÜKSEK **0**, ORTA **1**, DÜŞÜK **5**. İncelenen tam SHA: `2f958e03129194880c9d6deaabb8c663cb1baf84`.
**Merge tavsiyesi: ŞİMDİLİK HAYIR.** PR kendi beyanıyla da kapanış kayıtları (DECISION_LOG satırı, bağımsız `D-221-review.json`, CI verify kaydı) olmadan gate'ten geçemez; ayrıca ana teslimatın (pilot testinin CI'da koşması) hiçbir CI kanıtı yok. Faturalama engeli kalkıp `ubuntu`+`windows`+`gate` yeşil olunca, bağımsız review kaydı `yuksek=0` ile eklenince ve D-1/D-2 düzeltilince merge edilebilir. YÜKSEK bulgu yok; mevcut hali kapı atlatması, yetki yükseltmesi, sır sızması veya kayıt sahteciliği içermiyor.

SONUC: YUKSEK=0 ORTA=1 DUSUK=5
reviewed_sha: 2f958e03129194880c9d6deaabb8c663cb1baf84
builder_model: devin (Claude Opus 5.5)
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, dsh headless read-only)
KANIT: git diff --check origin/master...HEAD | exit=0
KANIT: git diff --stat origin/master...HEAD | exit=0
KANIT: git log --oneline -5 | exit=0
