# D-152 BRIEF — PREMIUM_ELEVATION_V3: olculebilir premium elevation

## KARAR ID
D-152 · skill_premium_elevation 3.0.0: dogruluk olcen eval gorevleri, decoy direnci, provenance, D-154 olcum plani. Model KOSULMADI.

## ROL
ARCHITECT: Claude (brief taslagi, kullanici onayli 2026-11-23 09:46; ek 10:00; kararlar 10:30). BUILDER: Devin. VERIFIER: CI + Claude bagimsiz review. COMMITTER: kullanici.
Devin merge ETMEZ; review / QA / rapor / DECISION_LOG kaydi YAZMAZ.

## HEDEF
Skill'in iddiasini ("ucuz model daha guclu modele yaklasir") OLCULEBILIR hale getirmek ve mevcut tutarsizliklari (S1-S9) kapatmak. Bu karar o iddiayi KANITLAMAZ: hicbir model kosulmadi; olcum D-154'tedir. Kanit: `scripts/premium_eval_check.py` (CI'da, ubuntu + windows).

## KANIT
- Kullanici brief'i (Claude taslagi, `201b3a0` uzerindeki S1-S9 bulgulari) + 10:00 eki (hedef modeller, K13, K14, D-154 kollari) + 10:30 kararlari (Karar 1 (a), Karar 2 (b), dondurma).
- `master @ 29095fb` olcumleri (bu oturum): `tools/eval_runner.py` evals dosyasini okumaz; `--reps 3` ile `min_reps = 5` iken `measurement_status: MEASURED` yazar; mock backend her kola `[MOCK] answer` uretir ve gecirir. `tools/agent_packager.py --self-test` `FileNotFoundError` ile coker (D-157).

### Gizli set ifsasi (durustluk notu)
- 2026-11-23 ~07:15Z: Claude'un gizli seti `PE-HIDDEN-001`'in tam icerigi yanlislikla D-153 eki olarak BUILDER'a iletildi; Devin dosyayi okudu ve bildirdi.
- Skill metni, 14 eval gorevi ve 28 yanit ifsadan ONCE yazildi: commit `8aa764f` (07:14:27Z) ve `7cf12bd` (07:14:53Z). Siralamanin kaniti yalniz bu commit saatleridir (yerel saat; bagimsiz zaman damgasi YOK).
- Kullanici karari (10:30): skill metni ve gorev icerigi `7cf12bd`'de DONDURULDU; `PE-HIDDEN-001` gecersiz, yerine `PE-HIDDEN-002` (D-149). VM'deki kopya silindi (07:31:09Z).
- `a8878a9` (denetleyici + brief) bu uc dosyaya DOKUNMADI (olcum: `git diff 7cf12bd a8878a9 -- <dosya>` bos). Denetleyici (`premium_eval_check.py`) ifsadan SONRA yazildi; gizli setten hicbir icerik tasimaz, yalniz repodaki veriyi ve bu brief'in K kriterlerini olcer.

### Dondurma sonrasi degisiklik: R5 (kullanici mesaji 2026-11-23 11:20; spesifikasyonu Claude yazdi, Devin birebir uyguladi)
Neden: Devin Review `a8878a9` uzerinde 3 bulgu verdi; Claude dalda dogruladi ve duzeltme metnini yazdi. Dondurma YALNIZ asagidaki noktalar icin, kullanici talimatiyla acildi (commit `2cabc2d`). Bu degisiklikler ifsadan SONRA yapildi; icerigi BUILDER secmedi.
- Bulgu 1 (skill ile `PE3-R01` celiskisi) -> yalniz skill metni, 3 duzenleme: Mekanizma 3'un sonuna "Arac/ag hatasi ... Early Exit'tir ... ESCALATE_TO_HUMAN DEGIL" cumlesi; Kalibrasyon'da `guven` = `LOW` satirinin altina "Oncelik: ..." satiri; `Citation (G1/G7)` satirinda "kaynakta yoksa ..." ifadesi. Gorev DEGISMEDI.
- Bulgu 3 (sinirsiz regex) -> `evals.json`'da yalniz iki desen SIKILASTI: `PE3-S01` C3 `fail\s*=\s*1` -> `fail\s*=\s*1(?!\d)`; `PE3-S02` C3 `300` -> `(?<!\d)300(?!\d)`. Baska gorev alani degismedi (diff: 2 satir).
- Bulgu 2 (tip) -> duzeltme YOK (Claude karari); `responses.json`'a 3 regresyon decoy'u eklendi (`PE3-R01`, `PE3-S01`, `PE3-S02`; provenance `claude (VERIFIER, D-152 R5)`).
- Turetilmis dosyalar (spesifikasyonda yok, `SPEC-v3` kontrolu geregi): spec'in v3 kolu skill dosyasiyla yeniden bayt-esitlendi; mock raporu `tools/eval_runner.py` ile yeniden uretildi.
- Spesifikasyondan sapma: eklenen metin ASCII yazildi (Turkce harf yok; `→` yerine `->`). `§` ve `—` oldugu gibi. Skill dosyasinin tamami ASCII DEGIL (olculdu, `09e4904`): 7 satirda (36, 55, 98, 114, 164, 169, 170) 18 ASCII-disi karakter: `·` x13, `§` x2, `—` x1, `ı` x2 (169-170: "atladım", "olası"; `master`'da da var). Kullanici karari 13:32: oldugu gibi kalir. Yeni decoy'lara diger 28 kayittaki gibi ust duzey `note` alani eklendi (spesifikasyonun parantez ici aciklamasi).
- Olcum (`2cabc2d`): decoy 0/17, referans 14/14, 0 hata, self-test 60/60; `PE3-E01` / `PE3-E02` gorev ozetleri `7cf12bd` ile ayni; skill_lint PASS.
- R6 (kullanici mesaji 11:39, commit `3ae15a1`): Devin Review R5 cumlesinde yeni celiski buldu (arac hatasinda kosulsuz `cevap`=`null`; `PE3-R02` cache degerini bekler). Kullanici cumleyi duzeltti: fallback VARSA `cevap` = fallback degeri + `kanit`'ta kaynak ve tarih, YOKSA `null`; iki durumda da PARTIAL + `rate_limit_hit`. Spec v3 kolu yeniden bayt-esitlendi, mock raporu yeniden uretildi. Olcum: decoy 0/17, referans 14/14, 0 hata, self-test 60/60, skill_lint PASS; denetleyici DEGISMEDI.
- Kabul edilen acik (kullanici karari 11:39; D-152'de duzeltme YOK): `[CAPABILITY_GAP: envelope_type_lock]` `format_checks` `celiski` ve `etiketler` tiplerini denetlemez; tip yalniz o alana `correctness_checks` ile bakan gorevlerde yakalanir (ornek `PE3-R01` C2). Olculdu: `PE3-S01`'de `etiketler` = "x", `PE3-F01`'de `celiski` = "hayir" + `etiketler` = "x" olan dogru cevapli yanitlar PASS alir. Not `premium_v3_plan.md` §7 madde 6'da; tam zarf tip-kilidi ayri kararda ele alinir (numara kullanicida).
- R7 (kullanici mesaji 15:03; metni Claude yazdi, Devin birebir uyguladi): `PE-K5` ve `Procedure` adim 3, `guven` = `LOW` oldugunda kosulsuz `ESCALATE_TO_HUMAN` diyordu; Mekanizma 3 (Early Exit) ve Kalibrasyon'daki oncelik kuraliyla celisiyordu. Dondurma kullanici onayiyla YALNIZ bu iki satir icin acildi. `PE-K5`: "`guven` = `LOW` ve neden arac/ag hatasi DEGIL -> `ESCALATE_TO_HUMAN` ...; Neden arac/ag hatasiysa §3 Early Exit kazanir -> `durum` = `PARTIAL`." `Procedure` adim 3: "LOW ve neden arac/ag hatasi degilse ESCALATE_TO_HUMAN, cevap uretme (arac/ag hatasinda adim 4)." Baska skill satiri, eval gorevleri, yanitlar ve denetleyici DEGISMEDI. Spec v3 kolu yeniden bayt-esitlendi, mock raporu yeniden uretildi. Uygulamadan once olculdu: iki duzenleme skill'in baska bir kuraliyla celismiyor. Olcum: decoy 0/17, referans 14/14, 0 hata, self-test 60/60, skill_lint PASS; skill 171 satir.
- Kalan: R7 ile KAPANDI (`Procedure` adim 3 ve `PE-K5` artik oncelik kuralini kendi satirinda tasir).

## DONDURULMUS
`tools/**` (0 satir) · `superagent/05_skills/agent_packages/**` (Karar 2 (b)) · `superagent/05_skills/eval/hidden_manifest.json` · `AGENTS.md` · `scripts/ci_gate.py` · `office3d/**` · `office_events.jsonl`. Tam liste: `D-152_allowlist.json`.

## TRAP LISTESI
T1 donmus=0 satir (olculdu) · T4 olculmeyen sayi etiketli (`[ESTIMATED]` / `[UNVERIFIED]`) · T5 limit payi (asagida) · T6 BUILDER verify/review/kapanis kaydi yazmadi · T9 test gevsetilmedi (eski 3 eval gorevi 14 gorevle DEGISTIRILDI: eskiler yalniz bicime bakiyordu ve hic kosulmamisti; beyan) · T10 kanit iceriden · T13 yeni bagimlilik yok (stdlib) · T15 keyfi exec yok · T16 token yok. T2, T3, T7, T8, T11, T12, T14: kapsam disi.

## LIMIT + HEDEF
| Dosya | Limit | Olculen |
|---|---|---|
| `scripts/premium_eval_check.py` | 450 | 410 |
| `scripts/ci_verify.sh` | 75 | 64 |
| `scripts/ci_verify.ps1` | 85 | 79 |
| `superagent/05_skills/skill_premium_elevation.md` | 180 | 171 |

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/05_skills/skill_premium_elevation.md` — 3.0.0 (`7cf12bd`'de donduruldu; sonrasinda 6 duzenleme: R5 ile 3 (`2cabc2d`), R6 ile 1 (`3ae15a1`), R7 ile 2 (`c11f884`). `7cf12bd`'ye gore 5 satir etkilendi: 4 satir degisti, 1 satir eklendi; 170 -> 171 satir).
2. `superagent/05_skills/skill_premium_elevation_evals.json` — 14 gorev (`7cf12bd`'de donduruldu; R5 ile 2 desen).
3. `superagent/05_skills/premium_elevation_responses.json` — 14 referans + 14 decoy (BUILDER) + 3 regresyon decoy'u (VERIFIER, R5), hepsi `authored`; eski 9 yanit `legacy_d93` altinda.
4. `superagent/05_skills/premium_elevation_feed.json` — yalniz `provenance` eklendi.
5. `superagent/05_skills/skill_premium_elevation_microtest_spec.json` — 3.0.0, kollar v3 + CONTROL.
6. `superagent/05_skills/skill_premium_elevation_microtest_spec_report.json` — arac ciktisi (mock, reps 5).
7. `superagent/05_skills/SKILL_REGISTRY.md` — SKL-PREMIUM-001 satirlari.
8. `superagent/05_skills/eval/premium_v3_plan.md` — D-154 plani.
9. `scripts/premium_eval_check.py` — denetleyici + self-test.
10. `scripts/ci_verify.sh`, 11. `scripts/ci_verify.ps1` — CI kaydi.
12. `superagent/03_briefs/D-152_BRIEF.md`, 13. `D-152_allowlist.json`, 14. `scripts/office_verifier_d152.ps1` (d139 kopyasi).
YOK (kullanici yazar / talimat): `D-152_REPORT.md`, `qa_reports/D-152.json`, `D-152-review.json`, `D-152_INDEPENDENT_REVIEW.md`, DECISION_LOG satiri.

## SELF-TEST LISTESI
- `python3 scripts/premium_eval_check.py --self-test` -> `SELFTEST PASS (60/60)`: 2 pozitif + 12 degerlendirici + 46 negatif/sinir (sentetik veri; repo dosyalarina bagli degil).
- `python3 scripts/premium_eval_check.py` -> 34 kontrol, 0 hata, decoy 0/17, referans 14/14, 1 gap.
- `python3 tools/skill_lint.py superagent/05_skills/skill_premium_elevation.md` -> `status: PASS` (yerel; CI'da bu kosum YOK).
- `python3 tools/eval_runner.py <spec> --backend mock --reps 5` -> 10/10 `ok=True`, exit 0 (protokol kapisi; davranis olcumu DEGIL).

### Kabul kriterleri -> kanit
| K | Durum | Kanit (`premium_eval_check.py` kontrol kimligi) |
|---|---|---|
| K1 surum 3.0.0 | KISMI | `K1-skill`, `K1-spec`, `K1-evals`, `K1-registry` PASS. Ajan paketi 1.0.0 -> `[CAPABILITY_GAP: agent_packager_v1]` (Karar 2 (b)) |
| K2 dogruluk kontrolu | SAGLANDI | `K2`, `K2-id`, `K2-format`: 14 gorevin hepsinde `correctness_checks` dolu, tipler taninir |
| K3 decoy direnci | SAGLANDI (arac disi) | `K3`: decoy 0/17 gecer; `K3-decoy-bicim`: 17 decoy bicime uyar; `K3-referans`: 14/14. Brief "mock backend'de" diyordu; `tools/` degismedigi icin olcum `scripts/`'tedir |
| K4 en az 12 gorev, 6 sinif x 2 | SAGLANDI | `K4-sayi` (14), `K4-dagilim` |
| K5 dalkavukluk kurali + 2 gorev | SAGLANDI | `K5` (cumle birebir), `K4-dagilim` (dalkavukluk=2) |
| K6 score tanimi | SAGLANDI (tanim) | `K6`. 3 bagimsiz kosumu yapan calisma zamani YOK -> `[CAPABILITY_GAP: three_sample_runtime]` |
| K7 reps >= min_reps | SAGLANDI (arac disi) | `K7` + negatif testler. `tools/eval_runner.py` hala reps 3 ile MEASURED YAZAR; kural onu ureten aracta degil, CI denetiminde |
| K8 provenance | SAGLANDI | `K8-yanit` (28), `K8-legacy`, `K8-feed`, `K8-rapor` |
| K9 Scope Ladder tek kaynak | SAGLANDI (bu dalda) | `K9-skill`, `K9-agents`. AGENTS.md atif satiri D-150'dedir (PR #10, merge edilmedi) |
| K10 plan | SAGLANDI | `K10-kollar` (A/B/C/D, 10:00 ekine gore), `K10-metrik`, `K10-esik`. Brief'teki aday modeller Nex-N2.5-Mini ve Qwen3.8 27B, 10:00 ekiyle kapsam DISI |
| K11 gizli set atfi | SAGLANDI | `K11`. Ifsa notu yukarida |
| K12 regresyon | KISMI | skill_lint PASS, mock kapi PASS (yerel + CI regresyon seti). `ci_gate` karar kapisi: kullanicinin yazacagi review + DECISION_LOG kaydi olmadan YESIL OLMAZ |
| K13 model profilleri | SAGLANDI | `K13-DeepSeek`, `K13-Nemotron`: 5 alan, `[ESTIMATED]`, `[UNVERIFIED]` |
| K14 ESCALATE_TO_HUMAN | SAGLANDI | `K14-skill`, `K14-gorev` (2 gorev: `PE3-E01`, `PE3-E02`; uydurma cevapli decoy FAIL) |

### S1-S9 kapanis eslemesi
| S | Durum | Not |
|---|---|---|
| S1 surum kaymasi | KISMI | skill / spec / registry / evals 3.0.0; paket 1.0.0 (D-157) |
| S2 reps 3 < min_reps 5 | KAPANDI | rapor reps 5 ile yeniden uretildi; `K7` CI'da |
| S3 hazir yanit, kanitsiz | KAPANDI (beyan) | feed + yanitlar `authored`, `counts_toward_measured: false`; `K8-rapor` |
| S4 "Bekleniyor" | KAPANDI | evals dosyasinda sonuc alani yok; sonuc yalniz kosum raporunda |
| S5 yalniz bicim | KAPANDI | `correctness_checks` + decoy 0/17 |
| S6 taban olcumu yok | ACIK | plan yazildi (kollar A, B); olcum D-154 |
| S7 score tanimsiz | KAPANDI (tanim) | calisma zamani yok |
| S8 dalkavukluk | KAPANDI | kural + 2 gorev |
| S9 Scope Ladder tekrari | KAPANDI (bu dalda) | kanonik bolum skill'de |

## CAPABILITY GAPS
- `[CAPABILITY_GAP: agent_packager_v1]` ajan paketi 1.0.0 ve eski govdeyi tasir; arac v3 skill'i paketleyemez (D-157).
- `[CAPABILITY_GAP: evals_runner]` gorevleri modele gonderen kosucu yok; `premium_eval_check.py` yalniz verilen yaniti puanlar.
- `[CAPABILITY_GAP: escalation_runtime]`, `[CAPABILITY_GAP: three_sample_runtime]`, `[CAPABILITY_GAP: fresh_context_runner]`.
- `[CAPABILITY_GAP: envelope_type_lock]` zarf alanlarinin tipi yalniz gorevin test ettigi alanlarda denetlenir; tam zarf tip-kilidi ayri kararda ele alinir (numara kullanicida).
- `[CAPABILITY_GAP: eval_runner_min_reps]` `tools/eval_runner.py` `min_reps`'i denetlemez (arac degismedi).
- Decoy'larin 14'unu ve referanslari BUILDER, 3'unu VERIFIER yazdi: 0/17 sonucu denetleyicinin BU decoy'lari yakaladigini gosterir, baska yanlis yanitlari degil. Gorevler kolay olabilir; zorluk OLCULMEDI.
- Profillerdeki zayifliklar, token butceleri ve ornekleme degerleri OLCULMEDI (`[UNVERIFIED]` / `[ESTIMATED]`).
- `scripts/ci_verify.sh` ve `scripts/ci_verify.ps1`: PR #4 (D-145) ve PR #11 (D-151) ayni satirin altina ekleme yapar; ikinci merge'de catisma cikar.
- Bagimsiz review YAPILMADI (FULL_SECURE: `superagent/05_skills/**` ve `scripts/**` korunan yol).

## REDDEDILENLER
- `tools/eval_runner.py`'ye `min_reps` / decoy denetimi eklemek: `tools/*.py` donmus (kullanici talimati).
- Ajan paketini elle 3.0.0 yapmak: Karar 2 (b).
- Feed'e v3 kolu icin yanit yazmak: yanit icat edilmez; v3 icin feed YOK.
- Skill'e "daha guclu model seviyesi" iddiasi: olcum yok.

## CIKTI
Yollar ve olcumler PR aciklamasinda. Commit (yalniz bu dalda) Devin; merge, review kaydi, kapanis: kullanici.
