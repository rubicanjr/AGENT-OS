# D-266 — İz kaydında maskeleme ve yazılamayan devam kaydı

## Gerçek Durum (kanıta bağlı)
Taban `bce3ae8` + D-265 yaması. **[ÖLÇÜLDÜ]** = Linux, uydurma değer. CI, Windows ve gerçek sağlayıcı kanıtı **değildir**. Satır numaraları tabandandır.

## KARAR ID
D-266 · `trace.jsonl` maskelemesi `agent_loop.py` içinde; yazılamayan `checkpoint.json` bildirilir.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız inceleme YAPILMADI.

## HEDEF
İz satırı gizli değer, e-posta ve telefon taşımasın; `tools/tracing.py` değişmesin. Devam kaydı yazılamazsa eski kayıttan yanlış devam edilmesin.

## KANIT
`tools/agent_loop.py` korunan yol listesinde (`scripts/ci_protected_paths.txt`), CODEOWNERS'ta ve `independent_audit.py` `FROZEN` listesinde yok.

**İzi yazanlar**

| Yer | Yazdığı | Nesne |
|---|---|---|
| `agent_loop.py:126` | `Tracer` kuran tek ürün satırı | — |
| `agent_loop.py:142`, `:161`, `:173`, `:181`, `:186`, `:213` | Başlangıç, adım, engel, bitiş (`reason` = hata metni) | Aynı `tr` |
| `compaction.py:118`-`:144` | Sıkıştırma olayları | `agent_loop.py:150`'den gelen `tr` |
| `approvals.py:260` | Politika engeli | `agent_loop` içinden gelen `tr` |
| `eval_runner.py:169` | Yalnız dosya yolunu verir | `Harness` kurar |
| `tracing.py` kendi testi | Geçici dosya | Doğrudan `Tracer` |

`agent_loop` dışında kendi `Tracer`'ını kuran ürün kodu yok; açık kalan çağıran yok.

**İzi okuyanlar:** Yalnız `tracing.read_trace`; üründe çağıranı yok, yalnız kendi testi kullanır.

**Yanlış devam [ÖLÇÜLDÜ, gerçek yol]:** Üç adımı bitmiş bir koşu kaydını bıraktı. Aynı `rep`/`arm` ile ikinci koşu ikinci adımda onay bekledi, kaydı yazılamadı. `CHECKPOINT_RESUME=1` ile devam edildiğinde ikinci planın üç adımı da atlandı; onay bekleyen `open_pr` hiç koşmadı ve sonuç hatasız döndü.

## TASARIM
1. `MaskeliTracer(Tracer)`: `log` verisini `mask_value` ile maskeleyip üst sınıfa verir. Bütün yazanlar aynı nesneyi kullandığı için hepsi kapsanır.
2. `skill`, `arm`, `name`, `hook_type` kimliktir, bu katmanda değişmez. `run_id`, zaman ve olay türü zaten verinin dışındadır; sayılar aynen kalır. `tracing.scrub` çalışmaya devam eder.
3. `_duraklat`: kayıt yazılamazsa eski kaydı siler ve koşuyu `checkpoint_yazilamadi` hatasıyla döndürür. Silinen kayıt, yazım başarılı olsaydı zaten üzerine yazılacak olandır.
4. Eski kayıt da silinemezse hata `checkpoint_yazilamadi_eski_kayit_silinemedi` olur. Bellekteki `resume_state` iki durumda da döner.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/tracing.py`, `tools/compaction.py`, `tools/independent_audit.py`, `tools/approvals.py`, `tools/redaction.py`, `tools/office_control.py`, `tools/office_pilot*.py`, `office3d/`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: mevcut test değişmedi, yalnız yenisi eklendi.

## LIMIT + HEDEF
`D-266_allowlist.json` içindedir. `agent_loop.py` için önceki limit yok (D-168 notu); 400 ilk limittir.

## ARTEFAKT LISTESI
1. `tools/agent_loop.py` — `MaskeliTracer`, `_duraklat`, D266-1–D266-5.
2. `scripts/ci_regression.txt` — `agent_loop 26`; modül önceden bu listede yoktu.
3. `scripts/office_verifier_d266.ps1` — D-139 şablonu.
4. `superagent/03_briefs/D-266_BRIEF.md`.
5. `superagent/03_briefs/D-266_allowlist.json`.
6. `superagent/03_briefs/D-266_REPORT.md`.
7. `superagent/04_docs_memory_context/qa_reports/D-266.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| D266-1 | İz dosyasında gizli değer ve e-posta yok, SHA duruyor |
| D266-2 | Olay sırası, kimlik, sayılar aynen; çağırana dönen hata metni değişmez |
| D266-3 | Kayıt yazılamazsa eski kayıt silinir, devam hiçbir adımı atlamaz |
| D266-4, D266-5 | Hata bildirilir, bellekteki durum kalır; başarılı yazımda hata yok |

## CAPABILITY GAPS
- [CAPABILITY_GAP: checkpoint_plan_kimligi] Kayıtta plan kimliği yok ve biten koşu kaydı silmez. Yazım başarılı olsa bile aynı `rep`/`arm` ile koşan başka bir plan `CHECKPOINT_RESUME=1` iken adım atlar [ÖLÇÜLDÜ]. Devam varsayılan olarak kapalıdır; düzeltmesi `approvals.py` ister, ayrı karar.
- [CAPABILITY_GAP: silinemeyen_eski_kayit] Dizin yazmaya kapalıysa eski kayıt kalır; hata adı bunu söyler, sonraki devamı engellemez.
- [CAPABILITY_GAP: iz_kimlik_alani] Kimlik alanında duran gizli değerden yalnız `tracing.scrub`'ın bildiği dört biçim kapanır.
- [CAPABILITY_GAP: dogrudan_tracer] `Tracer`'ı doğrudan kuran yeni kod maskelemeyi atlar.
- [CAPABILITY_GAP: eski_kayitlar] Önceden yazılmış iz satırları temizlenmez.

## REDDEDILENLER
- `tracing.py`'yi değiştirmek: denetim K5 bulgu verir.
- Kayıt yazılamadığında yalnız uyarmak: eski kayıt yanlış devama açık kalır.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
