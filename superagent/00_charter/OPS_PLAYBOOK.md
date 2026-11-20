# OPS PLAYBOOK — Onlem Kurallari

**Skill:** `skill_ops_playbook.md` · **Kaynak:** `tools/incident_log.py` · **Kural:** G-10 append-only; satir silinmez, durum yeni satirla degisir.
**Terfi kapisi:** PROMOTE → DRAFT (otomatik, recurrence >= 2) · ACTIVATE → ACTIVE (yalniz insan onayi, `--activate <rule_id> <approved_by>`). `brief_header()` yalniz ACTIVE kurallari enjekte eder; DRAFT'lar brief'e girmez.

## Kural Semasi

| event | rule_id | class_id | status | ts | approved_by | prevention |
|---|---|---|---|---|---|---|
| PROMOTE | RULE-INC-01 | INC-01 | DRAFT | 2026-11-20 | - | Yol islemlerinde mutlak yol kullan (os.path.abspath); cwd'ye guvenme. Dotnet/AppendAllText goreli yol hatasi tekrar etmesin. |
| PROMOTE | RULE-INC-02 | INC-02 | DRAFT | 2026-11-20 | - | Yer tutucu (<...YOL>, <DEGER>) asla literal yapistirilmaz; once gercek degerle degistir, sonra calistir. |
| PROMOTE | RULE-INC-03 | INC-03 | DRAFT | 2026-11-20 | - | Log satiri eklemeden once tekillik kontrolu yap; ayni karar (D-xxx) tek satir olur, cift append yasak. |
| PROMOTE | RULE-INC-04 | INC-04 | DRAFT | 2026-11-20 | - | CLI argumanini aracin usage() formatina gore ver (<path>=<max> gibi); argparse hatasini okumadan tekrar deneme. |
| PROMOTE | RULE-INC-05 | INC-05 | DRAFT | 2026-11-20 | - | Baglanti koparsa tek retry; ikinci kopmada dur, durumu bildir, modeli donguye sokma. |
| PROMOTE | RULE-INC-06 | INC-06 | DRAFT | 2026-11-20 | - | Satir limitine yazarken pay birak; teslim oncesi satir sayisini olcup raporla. Tam sinirda teslim etme. |
| PROMOTE | RULE-INC-07 | INC-07 | DRAFT | 2026-11-20 | - | QA skoru yalniz 5/3/0; total = puan toplami olmali; 4 gibi ara deger yazilmaz (K7 skala ihlali). |
| PROMOTE | RULE-INC-08 | INC-08 | DRAFT | 2026-11-20 | - | Grep desenini ASCII-safe capa ile kur; negatif kontrolu ters ornekle dogrula (TR/EN karakter tuzagi). |
| PROMOTE | RULE-INC-09 | INC-09 | DRAFT | 2026-11-20 | - | Erisim odeme duvari ise requires_payment=true yaz; gpt-6-luna 'Free' etiketi yaniltici, odeme kontrolu zorunlu. |
| PROMOTE | RULE-INC-10 | INC-10 | DRAFT | 2026-11-20 | - | Olculmemis sayiyi olcum gibi yazma; [ESTIMATED] veya [CAPABILITY_GAP] etiketle, kanit yoksa iddia yok. |

## Sinif Taksonomisi (olculmus 10 sinif)

| class_id | ad | yuzey |
|---|---|---|
| INC-00 | UNKNOWN (sinif uydurulmaz) | - |
| INC-01 | dotnet_cwd_relative_path | powershell |
| INC-02 | placeholder_literal_paste | powershell |
| INC-03 | double_log_append | tool |
| INC-04 | cli_arg_format_drift | powershell |
| INC-05 | model_spiral_conn_lost | model |
| INC-06 | line_cap_squeeze | kilo |
| INC-07 | qa_format_deviation | kilo |
| INC-08 | grep_false_positive | tool |
| INC-09 | payment_wall_mislabel | model |
| INC-10 | unmeasured_claim_in_log | kilo |

## Kullanim

1. Olay yasandi → `incident_log.record(symptom, decision_ref, surface)` (append-only).
2. Sinif `classify(symptom)` ile deterministik atanir; bilinmeyen → INC-00.
3. Tekrar sayimi `bump(class_id)`; recurrence >= 2 → `promote()` tek DRAFT satiri (idempotent).
4. Insan onayi → `activate(rule_id, approved_by)` (onaysiz cagri REJECTED).
5. Brief enjeksiyonu → `brief_header()` yalniz ACTIVE + odeme duvari uyarisi.

## Never-Cut

- Append-only guard (rewrite/silme reddi) ve insan onay kapisi.
- DRAFT'larin brief'e girmemesi.
- 10 tohum kuralin DRAFT olarak baslamasi; gecmis incident uydurulmaz.

## Capability Gaps

- `[CAPABILITY_GAP: llm_root_cause]` — Siniflandirma keyword tabanli; semantik kok neden cikarimi yok.
- `[CAPABILITY_GAP: auto_fix]` — Kurallar oneri uretir; kodu otomatik degistirmez (guvenli tasarim).
- `[CAPABILITY_GAP: cross_session_sync]` — `incidents.jsonl` tek repo; coklu makine senkronu yok.
- `[CAPABILITY_GAP: network_probe]` — Model erisimi canli prob edilmez; odeme duvari manuel dogrulanir.
| ACTIVATE | INC-01 | - | ACTIVE | 2026-11-20T12:55:15Z | rubic | - |
| ACTIVATE | INC-02 | - | ACTIVE | 2026-11-20T12:55:15Z | rubic | - |
| ACTIVATE | INC-03 | - | ACTIVE | 2026-11-20T12:55:15Z | rubic | - |
| ACTIVATE | INC-04 | - | ACTIVE | 2026-11-20T13:05:53Z | rubic | - |
| ACTIVATE | INC-05 | - | ACTIVE | 2026-11-20T13:05:53Z | rubic | - |
| ACTIVATE | INC-06 | - | ACTIVE | 2026-11-20T13:05:53Z | rubic | - |
| ACTIVATE | INC-07 | - | ACTIVE | 2026-11-20T13:05:54Z | rubic | - |
| ACTIVATE | INC-08 | - | ACTIVE | 2026-11-20T13:05:54Z | rubic | - |
| ACTIVATE | INC-09 | - | ACTIVE | 2026-11-20T13:05:54Z | rubic | - |
| ACTIVATE | INC-10 | - | ACTIVE | 2026-11-20T13:05:54Z | rubic | - |
