# MEMORY - AGENT OS Persistent Memory
Scope: PERSISTENT (yalnizca verified girdiler) + SESSION_ONLY blok
SonGuncelleme: 2026-11-19
Format: agents.md (human-readable, append-only, agent-managed)

## Kullanim Kurallari
- memory.save() yalnizca provenance'li girdi yazar (G-F32)
- verified=False girdiler buraya DEGIL, UNVERIFIED_CLAIMS.md'ye gider
- PII/credential otomatik redaction (G5)
- SESSION_ONLY blogu oturum sonunda temizlenir

## Ogrenilen Dersler (append-only)
- D-96: loop 5 satir core; harness = budget + guard + verification + tracing
- D-97: compaction sirasi CLEAR -> SUMMARY -> OPAQUE(gap); tool_call/result pair bozulmaz
- D-98: approvals kodda, prompt'ta degil; read_only paralel, write sirali
- D-99: memory write icin provenance gate sart (OF-014, henuz acik)
- D-102: approvals V2 - exec-policy deterministik exit (0 kos / 1 onay / 2 blok), pause != cancel (checkpoint.json), resume varsayilan KAPALI, live arac opt-in (LIVE_TOOLS)

## Acik Gap'ler
- heterogeneous_verifier_runtime, pass_k_runner, fresh_context_runner
- token_meter_runtime, privacy_enforcement_glue, trace_sink_rotation
- tool_registry_runtime, test_runner_integration, in_flight_call_preemption

## Hata Kayitlari / ERROR_LEDGER (append-only, D-184)
- ERR-01: etiket-kanit celiskisi — "Dogrulandi" etiketi vendor iddiasina verildi; duzeltme: vendor-only -> VENDOR_CLAIM, guven tavani 40 | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True
- ERR-02: dogrulanamaz atif — ic parca referansi (ornek bicim: ondalik-hanceli chunk atfi) URL yerine kullanildi; duzeltme: atif = URL + erisim tarihi | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True
- ERR-03: ikincil kaynagin birincil yerine gecmesi — blog kaynakli fiyat iddiasi kabul edildi ve curutuldu (C11); duzeltme: yuksek riskli spec icin iki bagimsiz birincil kaynak | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True
- ERR-04: kontrol edilmeden "dogrulanamadi" beyani — Astra bilgi kesme tarihi resmi dokumanda mevcuttu (2026-05-18); duzeltme: "dogrulanamadi" yalniz arama kaydiyla yazilir | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True
- ERR-05: kalibrasyonsuz guven — 90/85/70 sayilari rubrik atifsiz uretildi; duzeltme: guven rubrigi zorunlu alan | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True
- ERR-06: olcmeden suphe bulgusu — denetci (claude) DeepSeek asimetrik aktif-parametre iddiasini "tuhaf" diye isaretlemeye basladi; birincil kaynak dogruladi, iddia geri cekildi; duzeltme: suphe de olcum ister | provenance: source_type=denetim source_id=D-184 trust_tier=T1 verified=True

## Olcum Siniri (D-184)
- tasks_public.json 21 gorev -> Wilson yari-genisligi p=0.5'te +-21 pp (33 gorevle +-17 pp). %5 non-inferiority marji icin kol basina ~385 gorev gerekir. SONUC: mevcut setle model KARSILASTIRMASI yapilamaz; set yalniz REGRESYON TESPITI icin yeterlidir. | provenance: source_type=hesap source_id=D-184 trust_tier=T1 verified=True

## SESSION_ONLY (oturum sonunda silinir)
