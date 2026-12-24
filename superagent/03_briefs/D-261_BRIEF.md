# D-261 — Maskeleme açığını tek kalıp dosyasıyla kapatma

## Gerçek Durum (kanıta bağlı)
Taban `7bfe484180dc70e21fae02f2e8855f0eb4243d63`. **[ÖLÇÜLDÜ]** = Linux, uydurma değer, sahte sağlayıcı. CI, Windows ve gerçek sağlayıcı kanıtı **değildir**.

## KARAR ID
D-261 · biçimi belli gizli değerlerin ortak maskelenmesi.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız ön inceleme YAPILMADI. İlk sürüm (`6209b84`) incelendi: yüksek 1, orta 5, düşük 4. Bu sürümün incelemesi YAPILMADI.

## HEDEF
Aynı dört anahtar kalıbı yedi dosyada kopya duruyordu; bağlantı cümlesi, sertifika, özel anahtar ve webhook adresi hiçbirinde yoktu. Kalıplar tek dosyaya alınır, altı kullanıcı dosyası ona bağlanır, sağlayıcıya giden metin de maskelenir.

## KANIT
**K-1. Hangi değer hangi yolda açık kalıyordu** [ÖLÇÜLDÜ]. A = açık, K = kapalı.

| Değer | memory | memory_recall | privacy_log | tracing | fleet | agent_runner yanıtı | compaction_policy |
|---|---|---|---|---|---|---|---|
| Kişi adı | A | A | A | A | A | A | A |
| E-posta | K | A | K | A | A | A (paket isterse yanıt engellenir) | A |
| Bağlantı cümlesi, URL | A¹ | A | A¹ | A | A | A | A |
| Bağlantı cümlesi, `Password=` | A | K | A | A | A | A | A |
| Sertifika, özel anahtar | A | A | A | A | A | A | A |
| Slack, Discord webhook | A | A | A | A | A | A | A |
| `api_key=` | A | K | A | A | A | A | A |
| `DEVIN_API_KEY=`, JSON alanı | A | A | A | A | A | A | A |

¹ Sunucu adında nokta varsa (`parola@db.example.com`) e-posta kalıbı parolayı tesadüfen kapatır; `localhost` veya tek parçalı adda açık kalır.

**K-2. Değer nereye gidiyor** [ÖLÇÜLDÜ, uydurma parola ve e-posta]

| Yol | Hedef | Depodaki çağıran | Kullanım |
|---|---|---|---|
| `memory.MemoryLayer.save` | `MEMORY.md`, `UNVERIFIED_CLAIMS.md` (ikisi de git'te) | `agent_loop.run_once`, yalnız sabit özet yazar | Ofis servisi çağırmaz |
| `agent_runner._call` | **Sağlayıcıya HTTP isteği**: sistem metni, bellek, kullanıcı mesajı | `agent_runner --run` ve `AGENT_OS_LIVE=1` | Elle; giden metin hiç maskelenmiyordu |
| `agent_runner.scrub` | Ekran, bellek içi geçmiş | aynı | Elle |
| `tracing.scrub` | `trace.jsonl` (git dışı) | `agent_loop`, `eval_runner` | Elle; `tr.end(reason=...)` hata metnini taşır |
| `fleet.scrub` | Yalnız bellek içi gelen kutusu | `--fleet-demo`, self-test | Demo |
| `memory_recall.redact` | SQLite dosyası | **Yok** | Kullanılmıyor |
| `privacy_log.redact` | Dönüş değeri; dosyaya yalnız bayrak | **Yok** | Kullanılmıyor |
| `compaction_policy.compress` | Geçici dizinde ham `.original` kopyası | **Yok** (yalnız `fit_budget` kullanılır) | Kullanılmıyor |
| `office_control` | Yalnız kendi oturum anahtarı | Konsol | Canlı; dokunulmadı |

**K-3. Maskeleme hiç olmayan yazma noktaları** [ÖLÇÜLDÜ]: `office_stream --emit` (günlük), `incident_log.record` (`incidents.jsonl`), `approvals.pause_checkpoint` (`checkpoint.json`, 0600). Konsolun `emit` süzgeci bağlantı cümlesini reddeder, `sk-` biçimli anahtarı kabul eder.

**K-4. Yanlış maskeleme** [ÖLÇÜLDÜ]: depodaki 849 metin dosyası, 102.437 satır.

| Kalıp | Eski, değişen satır | Yeni, değişen satır | Yenideki yanlışlar |
|---|---|---|---|
| Telefon | 644 (SHA, CI koşu numarası, renk kodu, görev kimliği) | 0 | 0 |
| E-posta | 21 (3'ü paket sürümü) | 18 | 1: `actions/checkout@08c6903...` (eskisi de bozuyordu) |
| Gizli değer | 15 | 20 | 0; artanlar uydurma test değerleri ve README'deki `sealed_token=` |

**K-5. Kişi adı.** "Büyük harfle başlayan iki sözcük" kalıbı aynı depoda 3.189 kez eşleşti. İlk 12 eşleşmenin hiçbiri kişi adı değil ("Object System", "Gercek Durum", "Devin Review"). Küçük harfle yazılan adı da kaçırır. Güvenilir değil: kapsam dışı.

**K-6. Dış incelemeden sonra** [ÖLÇÜLDÜ]. İlk sürümün geniş maskesi sistem metnindeki `{"token": "string"}` örneğini `{"token": "[ENV:REDACTED]"}` yapıyor, `{"token": 123456789012}` yanıtının JSON'ını bozuyordu.

## TASARIM
`tools/redaction.py` iki küme sunar. Dosya, ağ ve durum yok.

| Küme | İçerik | Nerede |
|---|---|---|
| Dar: `mask_strict`, `has_secret` | Özel anahtar, sertifika; Slack, Discord, Teams, Zapier, Telegram adresi; URL içindeki kullanıcı:parola; `Server=...;Password=...` dizisi; `sk-`, `gh?_`, `github_pat_`, `xox?-`, `AKIA`, `Bearer` | Yanıt engelleme ve sıkıştırma reddi; sağlayıcıya giden sistem metni; sağlayıcı yanıtı |
| Geniş: `mask_secrets` | Dar küme + adı parola, anahtar veya token olan alan (`pass_word` dahil) | Bellek yazımı, `fleet`, `privacy_log`, sağlayıcıya giden kullanıcı mesajı |

- E-posta ve telefon ayrı işlevdedir. Giden metinde e-posta, sistem metni dahil, yalnız paket `pii_redaction` isterse kapanır.
- Bitişi olmayan özel anahtar metnin sonuna kadar kapanır.
- Geniş kümede referans ve kod (`$VAR`, `os.environ`, `self.x`, işlev çağrısı, yol) maskelenmez.
- `privacy_log.enforce`: ad=değer tek başına engellemez, maskeli geçer.
- `memory_recall`: e-posta, telefon ve `source` da maskelenir; eski `CRED2` kalır. `memory`: etiketler de maskelenir.
- Altı modülün eski kalıpları `redaction.py` testinde sabittir. Kural: eski yakalıyorsa yeni de yakalar.

**Eskiden yakalanıp bilerek bırakılanlar.** Başka her fark testi düşürür.

| Bırakılan | Gerekçe |
|---|---|
| `git@host:yol`, `ssh://git@host/` | Git adresi, kişi değil. `git@firma.com` ve `git@firma.com: selam` maskelenir |
| `ad@1.2`, `ad@v1.2.3` | Paket sürümü. Dört parçalı IP (`u@10.0.0.1`) maskelenir |
| `task-`, `disk-`, `desk-`, `risk-`, `mask-`, `dusk-`, `kiosk-`, `subtask-`, `asterisk-` + yalnız küçük harf/rakam ya da tek sözcük | Görev kimliği ve düz metin. `disk-ABCD1234EFGH` ve `mysk-abcd1234` maskelenir |
| Ayraçsız rakam dizisi; yalnız `+`, `0[2-5]`, `90[2-5]`, `5` başlangıcı telefon sayılır. Son grubu 4 haneden kısa ayraçlı dizi | CI koşu numarası, SHA, tablo. `2125550100` açık kalır |

**Dar kümenin açık bıraktıkları.**
- Sistem metni: `password=...`, `api_key=...`, `?token=...`, JSON `"secret": "..."`. Sistem metnine yazılmış böyle bir değer sağlayıcıya gider.
- Sağlayıcı yanıtı: aynı alanlar ekranda görünür (eski davranış).
- Sıkıştırma: yalnız ad=değer içeren metnin ham kopyası geçici dizine yazılır (eski davranış; çağıran yok).

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/office_control.py`, `tools/office_pilot*.py`, `office3d/`, `scripts/ofis_guncelle.py`, `tools/tracing.py`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: mevcut test değişmedi, yalnız yeni test eklendi.

## LIMIT + HEDEF
`D-261_allowlist.json` içindedir. LIMIT SUPERSESSION: `agent_runner.py` 285→295, `ci_regression.txt` 36→38.

## ARTEFAKT LISTESI
1. `tools/redaction.py` — yeni kalıp dosyası ve 37 test.
2. `tools/agent_runner.py` — giden metin ve ortak kalıp.
3. `tools/memory.py` — ortak kalıp, etiket maskesi.
4. `tools/memory_recall.py` — ortak kalıp, e-posta, telefon, `source`.
5. `tools/privacy_log.py` — ortak kalıp.
6. `tools/fleet.py` — ortak kalıp.
7. `tools/compaction_policy.py` — ortak kalıp.
8. `tools/test_agent_runner.py` — R15–R17.
9. `scripts/ci_regression.txt` — iki yeni modül, artan asgari sayılar.
10. `scripts/ci_protected_paths.txt` — `tools/redaction.py`.
11. `scripts/office_verifier_d261.ps1` — D-139 şablonu.
12. `superagent/03_briefs/D-261_BRIEF.md`.
13. `superagent/03_briefs/D-261_allowlist.json`.
14. `superagent/03_briefs/D-261_REPORT.md`.
15. `superagent/04_docs_memory_context/qa_reports/D-261.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| `redaction` S1–S24 | Her gizli biçim kapanır; ikinci geçiş metni değiştirmez; maskeli JSON geçerli kalır |
| `redaction` K1, K2 | Ret kararı yalnız dar kümeyle verilir; ad=değer metni engellenmez ve dar maskede değişmez |
| `redaction` E1–E4 | Sabit tohumlu rastgele metinde eski altı modülün yakaladığı her değeri yeni kod da yakalar |
| `redaction` N1 | SHA, yol, görev kimliği, URL, koşu numarası, tarih ve kod aynen kalır |
| `redaction` P1, P2, B1, B2 | E-posta, telefon, boş girdi; 100 KB zorlayıcı girdide süre |
| `memory` T2c, `memory_recall` M17 | Diskte açık değer yok; SHA ve görev kimliği aynen |
| `privacy_log` D-261, `fleet` F13b, `compaction_policy` C15b, C15c | Yeni biçimler tanınır; ad=değer engellemez |
| `test_agent_runner` R15 | Sağlayıcıya giden gövdede açık değer yok; SHA aynen |
| `test_agent_runner` R16, R17 | Şema örneği aynen gider, kullanıcı mesajı geniş maskelenir; `?token=` yanıtı engellenmez |

## CAPABILITY GAPS
- [CAPABILITY_GAP: kisi_adi_maskeleme] K-5.
- [CAPABILITY_GAP: tracing_maskeleme] `independent_audit.py` K5 `tracing.py` değişen her commit'i reddeder; ayrı karar gerekir.
- [CAPABILITY_GAP: gunluk_maskeleme] `office_stream` pilot kartını ve özetini taşır; `office_pilot` bunu doğrular, dosyası bu işte kapalıdır.
- [CAPABILITY_GAP: konsol_emit_anahtari] Düzeltmesi `office_control.py` içindedir.
- [CAPABILITY_GAP: incident_checkpoint_maskeleme] İki yolda maskeleme hiç yok; bu karar var olan maskeleme yollarını düzeltir.
- [CAPABILITY_GAP: eski_kayitlar] Daha önce yazılmış dosyalar temizlenmez. `MEMORY.md` sağlayıcıya giderken maskelenir.
- [CAPABILITY_GAP: sistem_metni_ad_deger] "Dar kümenin açık bıraktıkları".
- [CAPABILITY_GAP: tanimsiz_bicim] Alan adı olmayan rastgele anahtar, parolasında `/` olan URL, rakamsız `parola: kelime`.

## REDDEDILENLER
- Adı tahminle maskelemek (K-5).
- Rastgele görünen her uzun diziyi kapatmak: SHA'ları bozar.
- Kullanılmayan modülleri silmek: ayrı karar.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
