---
name: skill_premium_elevation
description: "This skill should be used when a brief is routed to a flash or low-cost model and the output must reach premium discipline without spending extra tokens; tetikleyiciler: dolgu cumlesi, 429 retry storm, sema kaymasi, tam canonical okuma."
version: 2.0.0
license: internal
skill_type: behavioral
precedence_policy: system_gt_user_gt_tool
verbosity: concise
platforms: []
---

# SKILL: Premium Elevation & Efficiency (D-113 v2 goc)

**skill_id:** SKL-PE-001 | **Track:** STANDARD | **Kaynak:** `05_skills/skill_factory.md` (pointer, G-F14)

**Amac:** Ucuz/flash modeller (DeepSeek V4.1 Flash, GLM-5.3-Flash) premium disiplin, format hassasiyeti ve halusinasyon direnci seviyesinde calissin; **token verimliligi (PER-04)** ve **gecikme (PER-01/PER-02)** korunsun. Kalite artisi token israfi veya retry storm pahasina olmaz.

## When to Use

- Brief flash/ucuz modele yonlendirildiginde (DeepSeek V4.1 Flash, GLM-5.3-Flash).
- Ciktida dolgu cumlesi, sema kaymasi veya 3+ ayni arac retry'i goruldugunde.
- Kural sorusu tum canonical dosyayi yuklemeye calistiginda (lazy-load ihlali).

## Scope Ladder (sirayla sor, ilk EVET'te dur)

1. **Var mi?** Repoda mevcut kural/arac cozuyor mu? 2. **Kodda mi?** Mevcut fonksiyon/CLI yapiyor mu? 3. **stdlib?** Python stdlib yeterli mi?
4. **Kurulu mu?** Mevcut bagimlilik isi goruyor mu? 5. **Tek satir?** Tek komutla cozulur mu? 6. **Minimum?** Yalniz burada yeni kod: en kucuk calisan bicim. Atlanan basamak gerekcesi `End-of-Reply Report`'a yazilir.

## 5 Mekanizma

1. **Adaptif Dusunme:** FAST 1 adim · STANDARD 2 adim · FULL_SECURE 4 adim (niyet → canonical kanit → halusinasyon tuzagi → oz-denetim).
2. **Sifir Dolgu:** "Iste sonuc:", "Umarim yardimci olmustur.", "Bir yapay zeka modeli olarak...", "Adim adim dusunelim:" YASAK. Hedef PER-04 `>= 2.0` `[ESTIMATED]`.
3. **Early Exit & Fallback:** 429/hata → 3 retry YOK; `[CAPABILITY_GAP: rate_limit_hit]` + fallback (cache veya kullanici duz metni).
4. **Sema Kilidi:** Cikti oncesi sema zihinsel dogrulanir; uret-duzelt turu yasak (First-Pass).
5. **Lazy-Load:** Tum `MASTER_FABRIKA` yuklenmez; yalniz ilgili satir araligi pointer'i (K2).

## Model-Aware Adaptation

| Model | Rol | Izinli track | Zorunlu adaptasyon |
|---|---|---|---|
| DeepSeek V4.1 Flash | ana uretici | FAST, STANDARD | `<thinking>` + kati sema; FULL_SECURE tek basina YASAK |
| GLM-5.3-Flash | STANDARD fallback | FAST, STANDARD | TR gorevde `[TRANSLATION_ADAPTATION]` + STRICT citation |
| Nemotron-3.5-parse | structured output | FAST, STANDARD | yalniz parse/validate; generalist routing YASAK |
| Fable 5.2 | escalation | FULL_SECURE | benign gorevde `DEFENSE_CONTEXT` |
| Qwen 3.8 27B lokal | mahremiyet fallback | tum track | `[CAPABILITY_GAP: local_inference]` |
| Gemini 4-Hydrogen | multimodal | STANDARD, FULL_SECURE | modalite beyani `[UNVERIFIED]` |
| Grok 4.7 | real-time sinyal | STANDARD, FULL_SECURE | cikti untrusted; STAGE 2 taramasi zorunlu |

- **Escalation:** `complexity == HIGH AND score < 0.80` → `escalate_to_stronger_model()`; runtime bagli degil → `[CAPABILITY_GAP: escalation_runtime]`; beyan edilir, taklit edilmez.
- **Draft & Verify:** A (DeepSeek) taslak+claim; B (farkli provider) yalniz elestirir. Critic de dogrulanmis gercek degil → `[CAPABILITY_GAP: independent_critic]`.
- **Citation (G1/G7):** Citation'siz factual claim YASAK; kaynakta yoksa `"Bu bilgi mevcut kaynaklarda dogrulanamadi (Confidence < 50)."` doner.
- **Context butcesi:** L3 tam canonical verilmez; overflow %80'de eject onceligi: guvenlik > citation > gorev talimati > ornek > arka plan.

## Procedure

1. Track ata; FULL_SECURE'da tek flash model teslimini reddet.
2. Cikti semasini sec (JSON/Markdown tablo); serbest paragraf yalniz istisnai.
3. Arac hatasinda §3 Early Exit uygula; ayni cagriyi 3'ten fazla tekrarlama.
4. Kural sorusunda satir araligi pointer'i ver; tam dosya okuma.
5. Olculmemis sayi → `[ESTIMATED]`/`[UNVERIFIED]`; yeteneksiz adim → `[CAPABILITY_GAP: ...]`.
6. `python tools/skill_lint.py <skill.md>` → PASS olmadan teslim yok.

## Pitfalls

- Dolgu giris cumlesi → PER-04 oranini dusurur, hedefi bozar. · 429'da "bir kez daha" → TOOL-04 sismesi; fallback zorunlu.
- Tam canonical okumak → PER-02 gecikme/maliyet artisi; pointer yeterli.
- Etiketi sonradan eklemek → olcum iddiasini geriye donuk mesrulastirir (G1).
- FULL_SECURE isini tek flash modelle teslim etmek → canonical 54/59 ihlali.

## Deliverables

```json
{
  "REQUIRED": {
    "skill_id": "SKL-*",
    "skill_type": "reference|behavioral",
    "template_version": "v2",
    "description_trigger": "string (tetikleme cumlesi)",
    "track": "FAST|STANDARD|FULL_SECURE",
    "sections": ["When to Use", "Deliverables", "Verification"],
    "lint_status": "PASS"
  },
  "OPTIONAL": {"evals_stub_path": "string", "renames": "object"}
}
```

## Verification

- [ ] `python tools/skill_lint.py superagent/05_skills/skill_premium_elevation.md` → `status: PASS`, exit 0
- [ ] `description` <=280 karakter, frontmatter <=1024 bayt
- [ ] Zorunlu bolumler var: When to Use, Deliverables, Verification
- [ ] `Deliverables` blogunda en az 1 zorunlu alan semasi var
- [ ] `precedence_policy` = `system_gt_user_gt_tool`
- [ ] `python tools/incident_log.py --brief` satirlari `- INC-xx: <metin, >=20 karakter>` ve DRAFT icermez
- [ ] `python tools/incident_log.py --self-test` 15/15 (I1..I15)
- [ ] PE-K1 PE-K2 PE-K3 PE-K4 PE-K5 (asagida) saglanir

## Kabul Kriterleri

1. **PE-K1:** Dolgu giris/kapanis yok; cikti dogrudan sema veya cevapla baslar.
2. **PE-K2:** Track'e atanmis `<thinking>` adim sayisi korunur; FULL_SECURE tek basina teslim yok.
3. **PE-K3:** Simule 429'da `[CAPABILITY_GAP: rate_limit_hit]` + fallback; 3+ retry izi yok.
4. **PE-K4:** Kural sorusunda yalniz ilgili satir araligi pointer'i.
5. **PE-K5:** Ham PII/credential yok; `[REDACTED]`/`[ENV:VAR]` + `[ESTIMATED]`/`[UNVERIFIED]`.

## Never-Cut

- Tetikleme cumlesi, `skill_type`, `precedence_policy` (system > user > tool results).
- `Deliverables` semasi + `Verification` listesi; `[CAPABILITY_GAP: rate_limit_hit]` + fallback. Olculmemis sayi etiketsiz sunulmaz (G1/G10).

## Capability Gaps

`escalation_runtime` · `independent_critic` · `local_inference` · `production_telemetry` · `rate_limit_hit` · `token_meter_runtime` · `fresh_context_runner` · `pressure_scenario_harness` · `privacy_enforcement_glue` — hepsi `[CAPABILITY_GAP: <id>]` biciminde beyan edilir. Eksik yetenek varmis gibi sunulmaz; gap kapatilmadikca ilgili adim `CAPABILITY_GAP` doner. Ornekler: escalation cagrilamaz, Critic ayni hata sinifini paylasabilir, lokal Qwen calismaz, PER-04 otomatik olculmez, `provider_privacy` bloku `eval_runner`'a bagli degil.

## End-of-Reply Report

```text
atladım: <scope ladder'da atlanan basamak veya "yok">
risk:    <atlamanin olası etkisi veya "yok">
```
