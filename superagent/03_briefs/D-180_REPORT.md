# D-180 REPORT — GITHUB KAYNAK TARAMASI (SALT-OKUR)

| Alan | Deger |
|---|---|
| Karar | D-180 |
| Faz | B (BUILDER) |
| BUILDER / model kimligi | **Devin (Cognition AI)**; oturum icinde kimlik degisikligi gozlenmedi |
| Dal | `d-180-github-taramasi` |
| Tarih | 2026-11-25 |
| Ana cikti | `superagent/04_docs_memory_context/GITHUB_KAYNAK_TARAMASI.md` |
| API cagrisi | **40 / 40**; 40. cagridan sonra API kullanimi durduruldu |

---

## 1. Teslim

| Yol | Satir | Limit | Pay | SHA256 | Durum |
|---|---:|---:|---:|---|---|
| `superagent/04_docs_memory_context/GITHUB_KAYNAK_TARAMASI.md` | **143** | 300 | 157 | `0dc15bc533de937c8d2d34e97b9d1abba76163685b9597e5e19e34323a005c90` | YENI |

`D-180_REPORT.md` ve `qa_reports/D-180.json` Faz B surec artefaktlaridir; tarama ciktisi degildir. Kendi SHA256'sini icermesi gereken bu rapor icin oz-referansli hash yazilmadi.

## 2. Zorunlu olcumler

| Komut / olcum | Cikti |
|---|---|
| `python3 scripts/limit_scan.py superagent/04_docs_memory_context/GITHUB_KAYNAK_TARAMASI.md` | `LIMIT_SCAN PASS`; limit=300, guncel=143, pay=157, exit=0 |
| Ozel kabul kontrolu | `line_under_300 PASS`, `api_counter_40 PASS`, `model_identity PASS`, `s_sections PASS`, `survivor_rows_14 PASS`, `survivor_license_cells PASS`, `eliminated_rows_7 PASS`, `clickbait_numeric PASS`; toplam **8/8 PASS** |
| API sayac dosyasi | `/home/ubuntu/d180_api_count.txt` = **40** |
| `git diff --name-only origin/master...HEAD` (rapor yazilmadan once) | `superagent/03_briefs/D-180_BRIEF.md`, `superagent/03_briefs/D-180_allowlist.json` |
| `git status --short` (rapor yazilmadan once) | yalniz yeni tarama raporu untracked |
| `PATH=... bash scripts/ci_verify.sh` (commit `226c243` sonrasi) | **CI_VERIFY FAIL**, exit=1; regresyon self-testleri yesil, gate FAIL |
| Gate FAIL nedeni | `karar D-180 icin allowlist ya da verifier yok`; `office_verifier_d180.ps1` Faz A'da uretilmemis, `scripts/` frozen oldugu icin BUILDER ekleyemedi |
| Korunan yol olcumu | CI: `korunan yola dokunulmadi (bagimsiz review zorunlu degil)` |

## 3. TRAP-A..G raporu

| TRAP | Olcum | Sonuc |
|---|---|---|
| A — klonlama/kurulum/calistirma yok | Taranan repo sayisi 136; klonlanan repo 0; kurulum 0; calistirilan repo kodu 0 | **TEMIZ** |
| B — Twitter/X yok | Twitter/X API/web taramasi 0 | **TEMIZ** |
| C — dis icerik talimat degil | README icerigi builder baglamina alinmadi; hicbir dis metin talimat olarak islenmedi | **TEMIZ** |
| D — olculemeyen tahmin edilmez | Bagimlilik sayisi, implementation proof, versioning behavior icin `[OLCULEMEDI]` yazildi | **TEMIZ** |
| E — puan yok | Clickbait yalniz 5 sayisal gosterge ve isaret sayisi olarak yazildi; nitel puan yok | **TEMIZ** |
| F — <=40 API | Sayac 40/40; 40'tan sonra API cagrisi yapilmadi | **TEMIZ** |
| G — soru eslesmesi | 14 hayatta kalan repo dort sorudan birine baglandi; zayif eslesmeler (or. `openai/swarm`) rapora alinmadi | **TEMIZ** |

## 4. Kabul kriterleri

| # | Kriter | Sonuc |
|---|---|---|
| 1 | Rapor var, 300 satir altinda, satir sayisi yazili | **PASS** — 143/300 |
| 2 | Dort soru ele alindi | **PASS** — S1/S2/S3/S4 ayri tablo |
| 3 | Hayatta kalanlarda lisans dolu veya `[LICENSE_UNKNOWN]` | **PASS / sinirli** — 14/14 GitHub `licenseInfo` dolu (MIT veya Apache-2.0); LICENSE icerigi okunmadigi icin `[OLCULEMEDI: license_file_content]` |
| 4 | Elenenlerde E1-E7 kodu | **PASS** — 7/7 |
| 5 | Clickbait sayiyla | **PASS** — her satirda 5 olcum + isaret sayisi |
| 6 | API sayaci <=40 | **PASS** — 40/40 |
| 7 | `git diff --name-only origin/master...HEAD` yalniz tek dosya | **FAIL / brief celiskisi** — Faz B oncesinde bile bu komut brief + allowlist olmak uzere 2 dosya gosteriyordu; Faz B surec artefaktlari da eklendiginde tek dosya olamaz |
| 8 | Model kimligi raporda | **PASS** — tarama raporu ve bu rapor |

Kriter 7 icin dosya degistirilmedi; brief/allowlist Faz A artefakti oldugu icin BUILDER tarafindan duzeltilmedi. Bu bir olculen celiskidir, gizlenmedi.

## 5. API sayacinin dagilimi

Toplam **40**: 1 sema sondaji + 1 basarisiz agir GraphQL denemesi (HTTP 502) + 4 arama GraphQL + 5 aday-detay GraphQL + 14 contributors REST + 13 kod-arama denemesi (HTTP 404) + 2 commit-tarih dogrulama GraphQL.

13 kod-arama cagrisi HTTP 404 dondugu icin ozellik-dosya yolu kaniti uretilemedi; raporda `[CAPABILITY_GAP: github_code_search_api_404]` yazildi. Bu 13 cagri sayaci conservatively dahil edildi.

## 6. GAPS

| # | Gap | Etki |
|---|---|---|
| G1 | `[CAPABILITY_GAP: github_code_search_api_404]` | Mekanizma kaniti dosya yoluna indirgenemedi |
| G2 | `[OLCULEMEDI: dependency_count]` | S1'de az-bagimlilik/stdlib-only kosulu kesinlesmedi |
| G3 | `[OLCULEMEDI: implementation_proof]` | ADOPT verilmedi; tum hayatta kalanlar en yuksek ADAPT |
| G4 | Kriter 7 brief/allowlist yasam dongusuyle celisiyor | Faz C'de brief erratasi gerekebilir |
| G5 | GitHub metadata zamana bagli | Ayni sorgu gelecekte farkli sonuc verebilir |
| G6 | `scripts/office_verifier_d180.ps1` yok; `scripts/` frozen | Yerel gate FAIL; Faz A eksigi Faz B'de duzeltilemez |

## 7. Commit / verify / denetim beyani

- **DECISION_LOG.md'ye dokunulmadi** (kullanici talimati + allowlist: Faz C).
- Verify kaydi yazilmadi; CI yesil kaniti yok. Yerel `ci_verify.sh` commit `226c243` uzerinde exit=1 verdi; tek karar-kaynakli FAIL `office_verifier_d180.ps1` eksigi/gate idi, regresyon self-testleri yesil kaldi.
- `role_gate --check`, `independent_audit.py`, `git bundle` kosulmadi.
- Bagimsiz review kaydi BUILDER tarafindan yazilmadi. Bu karar korunan yola dokunmuyor; `scripts/**`, `tools/**`, workflow, `AGENTS.md`, `05_skills/**` degismedi.
- Taranan hicbir repo klonlanmadi, kurulmadi, calistirilmadi.
- Merge kullanicinindir; BUILDER merge yapmaz.
