# D-265 — Olay ve devam kayıtlarında maskeleme

## Gerçek Durum (kanıta bağlı)
Taban `bce3ae8b0e3fe2e213d4c4bdb037957bd0498fd8`. **[ÖLÇÜLDÜ]** = Linux, uydurma değer. CI, Windows ve gerçek sağlayıcı kanıtı **değildir**. Satır numaraları aksi yazılmadıkça tabandandır.

## KARAR ID
D-265 · `incidents.jsonl` ve `checkpoint.json` yazılırken maskeleme.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız inceleme YAPILMADI.

## HEDEF
Yeni yazılan olay satırı ve devam kaydı gizli değer, e-posta ve telefon taşımasın. Geri okunup karar veren alanlar aynen kalsın. Eski kayıtlar değişmesin.

## KANIT
**`tools/incidents.jsonl`** (yazan ve okuyan tek dosya `tools/incident_log.py`)

| İş | Yer | Kullandığı alan |
|---|---|---|
| Yazar: `record` | `:51` | Bütün alanlar. Depoda testler dışında çağıranı yok |
| Yazar: `activate` | `:79` | Son satırın `ACTIVE` kopyası; elle, `--activate` |
| Okur: `recurrence` | `:37` | `class_id` |
| Okur: `record` | `:46` | Satır sayısı; `incident_id` buradan |
| Okur: `activate` | `:74` | `class_id`, son satırın tamamı |
| Okur: `_inc_active` → `brief_header` | `:95`, `:98` | `class_id`, `status`, `prevention_rule` (yalnız ekrana metin) |

Serbest metin: `symptom`, `root_cause`, `fix`, `prevention_rule`. Diğer alanlar maskelenmez.

**`tools/checkpoint.json`** (git dışı, `CHECKPOINT_PATH` ile değişir)

| İş | Yer | Kullandığı alan |
|---|---|---|
| Yazar: `save_checkpoint` ← `pause_checkpoint` | `tools/approvals.py:95`, `:121` | Bütün durum |
| Çağıran: onay beklerken | `tools/agent_loop.py:169` | `messages`, adım, araç, `rep`, `arm` |
| Okur: `load_checkpoint` ← `resume_existing` | `tools/approvals.py:110`, `:128` | `rep`, `arm`, `completed_ids`, `step` |
| Okur: `output_from_messages` | `tools/approvals.py:156` | Araç mesajındaki `tests`, `touched_files` |
| Çağıran: devam ederken | `tools/agent_loop.py:139` | Tamamlanan adımlar, `tests`, `touched_files` |

`resume_existing` mesaj metnini geri vermez; metnin maskelenmesi devamı değiştirmez.

## TASARIM
1. `redaction.mask_value`: sözlük ve listeye girer; sayı, `bool`, `None` ve yapı aynen kalır. Alan adı `password`, `token` gibiyse metin değer tümüyle kapanır. JSON taşıyan metnin içine girilir ve sonuç geçerli JSON kalır. Değişiklik yoksa metin bayt-aynıdır.
2. `incident_log._satir`: yalnız dört serbest metin alanını maskeler. Sınıf, ham belirti metninden bulunur; maskeleme sınıflandırmayı etkilemez.
3. `approvals._maskeli`: yalnız `messages` içini maskeler. `role`, `name`, `tool_call_id`, araç çağrısı `id`/`type` ve araç mesajının `touched_files` listesi aynen kalır. Bellekteki mesajlar değişmez.
4. Maskelenemeyen durum (döngülü yapı) diske yazılmaz ve hata çağırana çıkar (önceki davranış gibi); önceki dosya kalır.
5. Eski satırlar yerinde kalır (append-only). `activate` eski bir satırı kopyalarsa kopya maskelidir.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/office_control.py`, `tools/office_pilot*.py`, `tools/office_stream.py`, `office3d/`, `scripts/ofis_guncelle.py`, `tools/tracing.py`, `tools/independent_audit.py`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: mevcut test değişmedi, yalnız yenisi eklendi.

## LIMIT + HEDEF
`D-265_allowlist.json` içindedir. LIMIT SUPERSESSION: `redaction.py` 200→225. `incident_log.py` 170'te kalır.

## ARTEFAKT LISTESI
1. `tools/redaction.py` — `mask_value`, V1–V3.
2. `tools/incident_log.py` — `_satir`, I16, I17.
3. `tools/approvals.py` — `_maskeli`.
4. `tools/test_approvals.py` — D265-1–D265-5.
5. `scripts/ci_regression.txt` — üç asgari sayı artar.
6. `scripts/office_verifier_d265.ps1` — D-139 şablonu.
7. `superagent/03_briefs/D-265_BRIEF.md`.
8. `superagent/03_briefs/D-265_allowlist.json`.
9. `superagent/03_briefs/D-265_REPORT.md`.
10. `superagent/04_docs_memory_context/qa_reports/D-265.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| `redaction` V1 | Alan adı, sayı ve dokunulmayan alan kuralı; JSON metni aynı sonucu verir; girdi değişmez |
| `redaction` V2, V3 | Gizli değer yoksa bayt-aynı; çok derin JSON hata vermez |
| `incident_log` I16 | Yeni satırlar maskeli, eski satır bayt-aynı, sınıf ve sayaç doğru |
| `incident_log` I17 | Sınıf tablosunun kural metinleri aynen geçer |
| `approvals` D265-1 | Diskte gizli değer ve e-posta yok, SHA duruyor |
| `approvals` D265-2, D265-3 | Adım, test izi, dosya yolları, kimlikler ve roller aynen |
| `approvals` D265-4, D265-5 | Bellekteki mesajlar aynen; maskelenemeyen durum yazılmaz |

## CAPABILITY GAPS
- [CAPABILITY_GAP: gunluk_maskeleme] Ofis günlüğü ve konsol girişi; öneri raporda.
- [CAPABILITY_GAP: tracing_maskeleme] Öneri raporda.
- [CAPABILITY_GAP: eski_kayitlar] Önceden yazılmış satırlar temizlenmez. `checkpoint.json` tek dosyadır, sonraki duraklamada üzerine yazılır.
- [CAPABILITY_GAP: ham_kalan_alanlar] Araç mesajının en dış `touched_files` yolunda, araç adında, `rep`/`arm` alanında ya da kimlik alanlarında duran gizli değer maskelenmez.
- [CAPABILITY_GAP: sayisal_deger] JSON'da sayı olarak duran gizli değer (`"token": 123456789012`) maskelenmez.
- [CAPABILITY_GAP: ayni_ada_dusen_alan] Alan adı e-posta olan iki kayıt aynı maskeye düşerse biri kaybolur; yalnız serbest metin, karar alanı değil.
- [CAPABILITY_GAP: onaylayan_adi] `--activate` komutundaki onaylayan adı `OPS_PLAYBOOK.md` satırına maskesiz yazılır; kimlik alanıdır, kapsam dışı.
- D-261'deki gap'ler (kişi adı, tanımsız biçim) burada da geçerlidir.

## REDDEDILENLER
- Bütün satırı metin olarak maskelemek: kimlik ve yolları bozabilir, JSON'ı kırabilir.
- Eski kayıtları temizlemek: append-only kuralına aykırı.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
