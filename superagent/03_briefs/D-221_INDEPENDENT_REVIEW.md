## Gerçek Durum (kanıta bağlı)

İncelenen head: `fb420ca843e87a7139abaa2ac162218165f385ae` — bu bir **merge commit** ("Merge remote-tracking branch 'origin/master' into d-221-regresyon-kapsami"). Base: `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`. Önceki incelenen: `2f958e03129194880c9d6deaabb8c663cb1baf84`.

Kapsam ayrımı (kendi ölçümüm, `git diff --name-status`):
- `7c0cf05..fb420ca` = **11 dosya, hepsi D-221**. Merge'in getirdiği upstream içerik (`AGENTS.md`, `office3d/**`, `tools/agent_packager.py`, `ROLE_SEPARATION.md`, `REVIEW_BRIEF_TEMPLATE.md`, D-213/D-216/D-220/D-222 dosyaları) **base'de zaten var**; PR katkısı değil, bu delta'da incelenmedi.
- `2f958e0..fb420ca` (asıl delta) = merge içeriği + PR'a ait **yalnız 2 dosya**: `scripts/ci_regression.txt` (`+agent_packager 25`) ve `superagent/03_briefs/D-221_REPORT.md` (kapanış yolu).
- Delta'da `scripts/ci_verify.sh`, `scripts/ci_verify.ps1`, `scripts/office_verifier_d221.ps1`, `D-221_allowlist.json`, `D-221_BRIEF.md` **değişmedi** (name-status ile ölçüldü).

Kendi ölçümlerim (builder raporundan bağımsız):

| Ölçüm | Yöntem | Sonuç |
|---|---|---|
| Review raporu bütünlüğü | `git show fb420ca:...INDEPENDENT_REVIEW.md \| sha256sum` | `36f6937445b5e0dda0e604f7803da477ed7a4e63db44b8673cd2fbbf15156249` = kayıttaki `report_sha256` **EŞLEŞTİ** |
| `reviewed_sha` kapsaması | `grep -c 2f958e0…` + `merge-base --is-ancestor` | raporda 3 kez geçiyor; `ANCESTOR_OK` |
| Regresyon listesi | `git diff 7c0cf05..fb420ca -- scripts/ci_regression.txt` | yalnız `+2` satır (`office_pairing 24`, `test_agent_runner 13`); hiçbir mevcut asgari düşmemiş |
| Limitler (ölçülebilen) | `wc -l` | `ci_verify.sh` 73/80, `ci_verify.ps1` 84/90, `ci_regression.txt` 23/30 — sınır içinde |
| Limitler (ölçülemeyen) | `wc -l` | `D-221_BRIEF.md`, `allowlist.json`, `office_verifier_d221.ps1`, `D-221_REPORT.md`, `D-221.json` çalışma ağacında **yok** (klon bu commit'te checkout değil) → **UNVERIFIED (koşulmadı)** |
| Reviewer defteri | `git show fb420ca:REVIEWER_REGISTRY.json` | `deepseek` → `kritik: true`, `url_tipi: bos_ya_da_https` (boş `session_url` geçerli) |
| Korunan yollar | `git show fb420ca:scripts/ci_protected_paths.txt` | `scripts/**`, `office3d/**`, `AGENTS.md`, `superagent/00_charter/**` korunuyor → bu PR review kaydı gerektirir, kayıt var |
| Gate delta mantığı | `sed -n '240,340p' scripts/ci_gate.py` | review sonrası kapanış-dışı değişiklik → `DELTA REVIEW` FAIL (fail-closed) |
| `closing()` içeriği | okunmadı (tur bitti) | **UNVERIFIED (koşulmadı)** |
| `ci_gate.py` fiilen koşumu | koşulmadı | **UNVERIFIED (koşulmadı)** |
| Verifier şablon türevi (d139→d221) | `diff <(...)` denemesi | `exit 2` (sh sözdizimi) → **UNVERIFIED (koşulmadı)** |

### A) Tehdit listesi

| Tehdit | Yüzey (dosya:satir) | Mevcut önlem | Kalan risk |
|---|---|---|---|
| Kapı atlatma: ölçümsüz yeşil | `scripts/ci_verify.sh:51`, `scripts/ci_verify.ps1:59`, `scripts/ci_gate.py:296-330` | Gate, PR içindeki PASS verify kaydını yalnız `verifier_actor=github-actions` + `gh api` run/`gate` job kontrolüyle kabul eder; CI hiç koşmadıysa kayıt üretilemez | CI faturalama engeli sürdükçe ana teslimat hiçbir run'da ölçülmedi (O-1) |
| Kapı girdisini PR'ın yazması | `superagent/03_briefs/D-221_allowlist.json:1-48`, `scripts/ci_regression.txt:20-23` | Gate regresyon tabanını base ∪ trust üst-küme + modül başına asgari ile okur; allowlist `unfrozen` dışı her yol frozen | Ölçüm betikleri (`ci_verify.*`) PR'ın kendi sürümü — sistemik `ci_tanimi_pr_icinden`, yeni değil |
| Dondurulmuş dosyanın görünmeden değişmesi | `scripts/office_verifier_d221.ps1` (yeni), `scripts/ci_verify.sh:27` | `verifier_copy_check` bayt-eşitlik + `ci_gate.py --frozen-only` (rename görünür, harf duyarlı) | Şablon türevi bu oturumda ölçülmedi (D-3) |
| Kullanıcı makinesinde kod / sır / egress | `scripts/ci_verify.sh`, `scripts/ci_verify.ps1` (yalnız CI'da koşar) | Delta'da yeni ağ çağrısı, token, subprocess, path değişikliği yok; CRLF düzeltmesi saf string işlemi | Yok (ölçüldü: delta 2 dosya) |
| Kayıt bütünlüğü: review/verify/DECISION_LOG | `superagent/04_docs_memory_context/qa_reports/D-221-review.json:1-28`, `DECISION_LOG.md:293` | `report_sha256` bayt-eşleşmesi **doğrulandı**; DECISION_LOG append-only; journal PR'da değişmiyor | Kaydın kokeni mekanik kanıtlanamaz (`review_provenance`, beyan edilmiş) |
| Review sonrası sessiz değişiklik | `scripts/ci_regression.txt` (delta), `scripts/ci_gate.py:261-273,385-389` | Gate `contributed()` ile review sonrası kapanış-dışı değişikliği yakalar | Yakalanınca **kırmızı** olur (atlatma değil), ama PR bu haliyle yeşile dönemez (O-2) |
| Beyan edilen gap'lerin doğruluğu | `DECISION_LOG.md:293` | `ci_execution`, `.d209-*` gitignore, "asgari sayılar sıfır paylı" beyanları ölçümle tutarlı | Telafi mekanizması yok; güven çapası operatör merge kararı |

### B) Bulgular

**O-1 — ORTA — (önceki bulgu, durum: ACIK) CI'da ana teslimatın ölçümü yok**
`scripts/ci_verify.sh:51`, `scripts/ci_verify.ps1:59`, `superagent/03_briefs/D-221_REPORT.md`, `DECISION_LOG.md:293`.
Senaryo: PR'ın tek amacı `test_office_pilot`'u her CI koşusuna sokmak; faturalama nedeniyle hiçbir run başlamadı, bu satırlar hiç çalışmadı. Delta'da bu durumu telafi eden bir mekanizma **eklenmedi**; DECISION_LOG satırı `ci_execution` gap'ini beyan ediyor (dürüst) ama telafi yok. Yerel iddialar (20 test OK) bu oturumda yeniden üretilmedi → **UNVERIFIED (koşulmadı)**.
Durum gerekçesi: `git diff 2f958e0..fb420ca` yalnız `ci_regression.txt` + `D-221_REPORT.md` içeriyor; CI kanıtı eklenmemiş.
Öneri: Faturalama açılınca aynı PR'da `ubuntu`+`windows`+`gate` yeşilini al; `test_office_pilot` satırının log'da koştuğunu run URL'siyle kayda bağla. O zamana kadar merge etme.

**O-2 — ORTA — (YENİ) Review sonrası head'de kapanış-dışı değişiklik: kayıt head'i kapsamıyor, gate DELTA REVIEW ister**
`scripts/ci_regression.txt` (delta `+agent_packager 25`), `superagent/04_docs_memory_context/qa_reports/D-221-review.json:3` (`reviewed_sha=2f958e0`), `scripts/ci_gate.py:261-273` ve `:385-389`.
Senaryo: `contributed(root, base, reviewed_sha, head, num)` fonksiyonu `since..head` arasındaki değişen yolları gezer; atlama koşulu `blob(since,p)==blob(mb,p) AND blob(head,p)==blob(base,p)`. `ci_regression.txt` için head blob'u (`5e6f8ec`) base blob'undan (`98d823e`) farklı (PR 2 satır ekliyor), dolayısıyla atlama **uygulanmaz** ve yol "review'dan sonra değişen, kapanış yolu değil" listesine girer → `ihlal=1` → `DELTA REVIEW` FAIL. `ci_regression.txt` `closing(num)` içinde değil (kapanış yolu değil). Sonuç: PR bu haliyle `gate` job'unda **kırmızı** olur; DECISION_LOG'daki `reviewed_sha` head'i kapsamıyor.
Not: Bu bir **atlatma değil, fail-closed blok** — güvenlik açısından doğru yönde, ama PR merge edilemez ve kayıt head ile tutarsız.
`closing()` içeriğini okumadım ve `ci_gate.py`'yi koşmadım → davranış **UNVERIFIED (koşulmadı)**; kod okumasına dayalı çıkarım.
Öneri: `fb420ca` (veya merge sonrası son head) üzerinde **delta review** yap ve `D-221-review.json`'ı yeni `reviewed_sha` + yeni `report_sha256` ile güncelle; ya da `ci_regression.txt` değişikliğini PR'dan çıkarıp base'den gelmesini bekle.

**D-1 — DÜŞÜK — (önceki bulgu, durum: KISMEN) Kesilen pilot koşusu repo kökünde izlenmemiş kalıntı bırakabilir**
`tools/test_office_pilot.py:103,117`; `.gitignore:19-22`.
Delta'da bu yola dokunulmadı; kalıntı temizliği mekanik olarak eklenmedi. Kirli ağaç CI'da kırmızıya yol açtığı için atlatma değil, gürültü riski. Temizlik davranışı **UNVERIFIED (koşulmadı)**.
Öneri: `TemporaryDirectory` kapsamını repo kökü dışına al veya `.d209-*` desenini `.gitignore`'a ekleyip ayrı kararla belgele.

**D-2 — DÜŞÜK — (YENİ) QA öz-değerlendirmesi ile review kaydı çelişiyor**
`superagent/04_docs_memory_context/qa_reports/D-221.json:15` ("bağımsız review yok") vs `superagent/04_docs_memory_context/qa_reports/D-221-review.json:1-28` (review kaydı mevcut).
Senaryo: `D-221.json` review'dan önce yazılmış ve sonra güncellenmemiş; okuyucu iki kayıttan farklı sonuç çıkarır. Gate bunu ölçmez (QA json zorunlu alan seti dışında).
Öneri: Kapanışta `D-221.json` notunu review referansıyla güncelle veya "review öncesi anlık görüntü" olarak açıkça etiketle.

**D-3 — DÜŞÜK — (YENİ) `agent_packager 25` asgarisi sıfır paylı ve D-221 kapsamı dışı bir modülü tabana sokuyor**
`scripts/ci_regression.txt:12` (`agent_packager 25`), `superagent/03_briefs/D-221_allowlist.json:1-48` (D-221 `unfrozen` listesinde `tools/agent_packager.py` yok).
Senaryo: Merge ile gelen bu satır, D-216 modülünü D-221 regresyon tabanına bağlıyor; modülde tek test kaybı D-221'i değil tüm CI'ı kırar. Asgari sayı geçen test sayısına eşit (pay yok) → INC-06 "pay bırak" ilkesiyle gerilim. Ayrıca D-221 allowlist kapsamı dışı bir modülün asgarisi D-221 PR'ında sabitleniyor.
Öneri: Asgariyi 1–2 pay bırakacak şekilde ayarla veya satırın D-216 kapanışına ait olduğunu `unfreeze_scope`'ta beyan et.

**D-4 — DÜŞÜK — (YENİ) Review oturum bağlantısı mekanik doğrulanamıyor**
`superagent/04_docs_memory_context/qa_reports/D-221-review.json:9-11` (`session_url: ""`, `dsh_session: "session-8f1cff61-…"`), `superagent/00_charter/REVIEWER_REGISTRY.json` (`deepseek` → `url_tipi: bos_ya_da_https`).
Senaryo: `deepseek` için boş `session_url` defterce geçerli olduğundan gate oturumun gerçekten bağımsız bir tur olduğunu ölçemez; `dsh_session` alanı gate tarafından okunmaz. Bu, beyan edilmiş `review_provenance` gap'inin somut tezahürü.
Öneri: `dsh_session`'ı defterde `url_tipi` desenine bağla (ör. `dsh_session` prefix zorunlu) veya D-222 kapsamında mekanik bağ kur.

**D-5 — DÜŞÜK — (YENİ) Verifier şablon türevliliği bu oturumda ölçülmedi**
`scripts/office_verifier_d221.ps1` (yeni dosya), `scripts/verifier_copy_check.py`.
Senaryo: `office_verifier_d221.ps1`'in `office_verifier_d139.ps1`'den yalnız `$did` farkıyla türediği iddiası doğrulanmadı; `diff <(...)` komutum `exit 2` (sh sözdizimi) ile düştü. Şablon sapması olsaydı `verifier_copy_check` CI'da yakalardı, ama bu oturumda **UNVERIFIED (koşulmadı)**.
Öneri: `python3 scripts/verifier_copy_check.py` çıktısını (exit 0) merge kanıtına ekle.

### C) Sonuç

`YUKSEK: 0 ORTA: 2 DUSUK: 5`

İncelenen tam SHA: `fb420ca843e87a7139abaa2ac162218165f385ae` (base `7c0cf054cc20379698484a3ea57bcf10bc0dafc8`, delta tabanı `2f958e03129194880c9d6deaabb8c663cb1baf84`).

**Merge tavsiyesi: MERGE YOK.**
Gerekçe: (1) O-1 — ana teslimatın CI kanıtı hiç yok, `ci_execution` gap'i telafisiz; (2) O-2 — review kaydı head'i kapsamıyor, `ci_regression.txt` review sonrası değişmiş, gate `DELTA REVIEW` ile kırmızı verecek (kod okuması; **UNVERIFIED (koşulmadı)**). YÜKSEK bulgu yok, yani gizli sızma/kapı atlatma kanıtı yok; blok tamamen "ölçüm ve kayıt tazeliği" kaynaklı. Yapılması gereken: faturalama açıldıktan sonra `ubuntu`+`windows`+`gate` yeşili + head üzerinde delta review + `D-221-review.json`'ın yeni `reviewed_sha`/`report_sha256` ile güncellenmesi.

### D) KANIT

komut: git diff --name-status 2f958e03129194880c9d6deaabb8c663cb1baf84..fb420ca843e87a7139abaa2ac162218165f385ae | exit: 0
komut: git log --oneline -6 fb420ca843e87a7139abaa2ac162218165f385ae | exit: 0
komut: git diff --name-status 7c0cf054cc20379698484a3ea57bcf10bc0dafc8..fb420ca843e87a7139abaa2ac162218165f385ae | exit: 0
komut: git diff 7c0cf054cc20379698484a3ea57bcf10bc0dafc8..fb420ca843e87a7139abaa2ac162218165f385ae -- scripts/ci_regression.txt scripts/ci_verify.sh scripts/ci_verify.ps1 superagent/00_charter/DECISION_LOG.md | exit: 0
komut: git diff 7c0cf054cc20379698484a3ea57bcf10bc0dafc8..fb420ca843e87a7139abaa2ac162218165f385ae -- scripts/ci_regression.txt superagent/03_briefs/D-221_allowlist.json superagent/04_docs_memory_context/qa_reports/D-221-review.json superagent/04_docs_memory_context/qa_reports/D-221.json | exit: 0
komut: git diff 7c0cf054cc20379698484a3ea57bcf10bc0dafc8..fb420ca843e87a7139abaa2ac162218165f385ae -- scripts/office_verifier_d221.ps1 | exit: 0
komut: sha256sum superagent/03_briefs/D-221_INDEPENDENT_REVIEW.md; wc -l scripts/ci_verify.ps1 scripts/ci_verify.sh scripts/ci_regression.txt superagent/03_briefs/D-221_BRIEF.md superagent/03_briefs/D-221_allowlist.json scripts/office_verifier_d221.ps1 superagent/03_briefs/D-221_REPORT.md superagent/04_docs_memory_context/qa_reports/D-221.json; ls -l tools/test_office_pilot.py tools/office_pairing.py tools/test_agent_runner.py | exit: 0
komut: grep -n "session_url\|report_sha256\|reviewed_sha\|CLOSING\|kapanis\|delta" scripts/ci_gate.py | head -60 | exit: 0
komut: git show fb420ca:superagent/03_briefs/D-221_INDEPENDENT_REVIEW.md | sha256sum; git show fb420ca:superagent/03_briefs/D-221_INDEPENDENT_REVIEW.md | grep -c "2f958e03129194880c9d6deaabb8c663cb1baf84"; git merge-base --is-ancestor 2f958e03129194880c9d6deaabb8c663cb1baf84 fb420ca && echo ANCESTOR_OK; git show fb420ca:superagent/03_briefs/D-221_INDEPENDENT_REVIEW.md | head -40 | exit: 0
komut: git show fb420ca:superagent/00_charter/REVIEWER_REGISTRY.json; echo ---; git show fb420ca:scripts/ci_protected_paths.txt; echo ---; git show fb420ca:scripts/ci_verify.ps1 | sed -n '1,40p' | exit: 0
komut: sed -n '240,340p' scripts/ci_gate.py | exit: 0
komut: diff <(git show fb420ca:scripts/office_verifier_d139.ps1) <(git show fb420ca:scripts/office_verifier_d221.ps1); echo "DIFF_EXIT=$?" | exit: 2
komut: git diff --name-status 2f958e03129194880c9d6deaabb8c663cb1baf84..fb420ca843e87a7139abaa2ac162218165f385ae -- scripts/ci_verify.sh scripts/ci_verify.ps1 scripts/ci_regression.txt scripts/office_verifier_d221.ps1 superagent/03_briefs/D-221_allowlist.json superagent/03_briefs/D-221_BRIEF.md superagent/03_briefs/D-221_REPORT.md; echo ---; git diff 2f958e03129194880c9d6deaabb8c663cb1baf84..fb420ca843e87a7139abaa2ac162218165f385ae -- scripts/ci_verify.sh scripts/ci_verify.ps1 scripts/ci_regression.txt | head -60 | exit: 0
komut: grep -n "def is_closing" -A 14 scripts/ci_gate.py; echo ---; grep -n "CLOSING\|closing" scripts/ci_gate.py | head -20 | exit: 0
reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
