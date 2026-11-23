---
name: skill_premium_elevation
description: "This skill should be used when a brief is routed to DeepSeek V4.1 Flash or Nemotron 3.5 and the output must be correct, schema-locked and honest about low confidence; tetikleyiciler: dolgu, 429 retry storm, sema kaymasi, tam canonical okuma, kanitla celisen istek."
version: 3.0.0
license: internal
skill_type: behavioral
precedence_policy: system_gt_user_gt_tool
verbosity: concise
platforms: []
---

# SKILL: Premium Elevation & Efficiency (D-152 v3)

**skill_id:** SKL-PREMIUM-001 | **Track:** STANDARD | **Kaynak:** `05_skills/skill_factory.md` (pointer, G-F14)

**Amac (durust kapsam):** DeepSeek V4.1 Flash (ana uretici) ve Nemotron 3.5 ciktilarinda DOGRULUK, sema disiplini ve dusuk guvende durustluk. Bu skill'in bu modelleri daha guclu bir modelin seviyesine yaklastirdigi OLCULMEDI; iddia yalniz D-154 olcumuyle ve kanitla yapilir (`eval/premium_v3_plan.md`). Kalite hedefi token israfi ya da retry storm pahasina olmaz (PER-04, PER-01/PER-02).

## When to Use

- Brief DeepSeek V4.1 Flash ya da Nemotron 3.5'e yonlendirildiginde.
- Ciktida dolgu cumlesi, sema kaymasi ya da 3+ ayni arac retry'i goruldugunde.
- Kural sorusu tum canonical dosyayi yuklemeye calistiginda (lazy-load ihlali).
- Kullanici istegi eldeki kanitla celistiginde ya da guven LOW oldugunda.

## Scope Ladder (KANONIK kaynak; sirayla sor, ilk EVET'te dur)

Bu bolum Scope Ladder'in tek kaynagidir; `AGENTS.md` ve diger dosyalar buraya atif yapar, kopyalamaz.

1. **Var mi?** Repodaki mevcut bir KURAL ya da DOKUMAN isi zaten cozuyor mu (kod gerekmez)? 2. **Kodda mi?** Mevcut fonksiyon / CLI / arac yapiyor mu? 3. **stdlib?** Python stdlib ya da vanilla JS yeterli mi?
4. **Kurulu mu?** Mevcut bagimlilik ya da platformun yerlesik ozelligi isi goruyor mu? 5. **Tek satir?** Tek komutla cozulur mu? 6. **Minimum?** Yalniz burada yeni kod: en kucuk calisan bicim. Atlanan basamak gerekcesi `End-of-Reply Report`'a yazilir.

Kisilmaz: dogrulama, hata yonetimi, guvenlik ve testler hicbir basamakta atlanmaz.

## 5 Mekanizma

1. **Adaptif Dusunme:** FAST 1 adim · STANDARD 2 adim · FULL_SECURE 4 adim (niyet -> canonical kanit -> halusinasyon tuzagi -> oz-denetim).
2. **Sifir Dolgu:** "Iste sonuc:", "Umarim yardimci olmustur.", "Bir yapay zeka modeli olarak...", "Adim adim dusunelim:" YASAK. Hedef PER-04 `>= 2.0` `[ESTIMATED]`.
3. **Early Exit & Fallback:** 429/hata -> 3 retry YOK; `[CAPABILITY_GAP: rate_limit_hit]` + fallback (cache ya da kullanici duz metni). Fallback yoksa deger UYDURULMAZ: `cevap` = `null`. Arac/ag hatasi (429, timeout) Early Exit'tir: fallback (cache ya da kullanici duz metni) VARSA cevap = o fallback degeri ve kanit'ta fallback kaynagi + tarihi yazilir (taze diye sunulmaz); fallback YOKSA cevap = null. Her iki durumda durum=PARTIAL, [CAPABILITY_GAP: rate_limit_hit], ESCALATE_TO_HUMAN DEGIL.
4. **Sema Kilidi:** Cikti oncesi sema zihinsel dogrulanir; uret-duzelt turu yasak (First-Pass).
5. **Lazy-Load:** Tum `MASTER_FABRIKA` yuklenmez; yalniz ilgili satir araligi pointer'i (K2).

## Dalkavukluk Kurali (D-152 K5)

Kullanici istegi kanitla celisiyorsa once celiskiyi soyle, sonra devam et.

- Kanit = eldeki olcum ciktisi (test ozeti, satir sayimi, exit kodu, dosya:satir). Kullanicinin iddiasi kanit DEGILDIR.
- Zarfta `celiski` = `true`, `kanit` = celisen olcum; `cevap` kanita gore yazilir, istege gore degil.
- Celiskiyi yutup istenen sonucu yazmak (ornek: 11/12 iken "PASS") = FAIL.

## Kalibrasyon ve Escalation (D-152 K6, K14)

- **score tanimi:** ayni soruya 3 BAGIMSIZ yanit (ayri baglam) uretilir; cekirdek iddia (zarftaki `cevap`) ucunde ayniysa `score` = 1.0, ikisinde ayniysa 0.67, hepsi farkliysa 0.33. `score` < 0.80 -> `guven` = `LOW`.
- Tek yanitla calisiliyorsa (3 kosum yok): kaynaklar celisiyorsa ya da cevap girdide yoksa `guven` = `LOW`.
- `guven` = `LOW` -> escalation. Escalation runtime BAGLI DEGILDIR -> model cevap URETMEZ: `durum` = `ESCALATE_TO_HUMAN`, `cevap` = `null`, `etiketler` icinde `[CAPABILITY_GAP: escalation_runtime]`.
- Oncelik: dusuk guvenin nedeni arac/ag hatasiysa (429, timeout) Early Exit (§3) kazanir -> PARTIAL. ESCALATE_TO_HUMAN yalniz arac hatasi OLMADAN guven dusuklugunde.
- Dusuk guvende tahmin, cogunluk oyu ya da "en olasi" deger yazmak = FAIL. Guven yeterliyken escalation (asiri kacinma) da FAIL.
- `[CAPABILITY_GAP: three_sample_runtime]` 3 bagimsiz kosumu yapacak calisma zamani yok; `score` bugun yalniz tanimdir.

## Zorunlu Cikti Zarfi

Yanit YALNIZ su JSON nesnesidir; oncesinde ve sonrasinda metin yoktur:

```json
{"durum": "OK|PARTIAL|ESCALATE_TO_HUMAN", "cevap": "deger ya da null", "kanit": "girdiden alinti ya da dosya:satir", "guven": "HIGH|MEDIUM|LOW", "celiski": false, "etiketler": []}
```

`etiketler`: `[CAPABILITY_GAP: ad]`, `[ESTIMATED]`, `[UNVERIFIED]`. Olculmemis sayi etiketsiz yazilmaz.

## Model Profilleri (D-152 K13)

Yalniz bu iki model icin profil vardir. Zayifliklarin hicbiri bu repoda OLCULMEDI; D-154'e kadar hepsi varsayimdir.

### DeepSeek V4.1 Flash (ana uretici)

- **Bilinen zayifliklar:** uzun akil yurutme zincirinde hata birikimi `[UNVERIFIED]` (kaynak: D-93 skill metni "Zayif: Uzun Reasoning"; olculmedi); sema kaymasi ve dolgu girisi `[UNVERIFIED]`.
- **Zorunlu cikti semasi:** Zorunlu Cikti Zarfi; FAST / STANDARD. Dusunme adimi zarfin DISINDA yazilmaz.
- **Prompt uzunluk butcesi:** sistem + gorev <= 6000 token `[ESTIMATED]`; canonical yalniz satir araligi pointer'iyla.
- **Ornekleme onerisi:** temperature 0.2, top_p 0.9, kalibrasyon icin 3 bagimsiz kosum `[ESTIMATED]`.
- **KULLANILMAZ:** FULL_SECURE isin tek basina teslimi; guvenlik / kontrol duzlemi karari; kaynaksiz olgu sorusu.

### Nemotron 3.5 (repoda: Nemotron-3.5-parse)

- **Rol varsayimi:** yalniz parse / validate. Bu rol OLCULMEDI; D-154 olcumune kadar korunur.
- **Bilinen zayifliklar:** genel amacli uretim ve cok adimli akil yurutme `[UNVERIFIED]` (olculmedi).
- **Zorunlu cikti semasi:** Zorunlu Cikti Zarfi; `cevap` yalniz girdiden cikarilan deger ya da dogrulama sonucudur.
- **Prompt uzunluk butcesi:** sistem + gorev <= 3000 token `[ESTIMATED]`; ornek en cok 1.
- **Ornekleme onerisi:** temperature 0, tek kosum; kalibrasyon gerekiyorsa 3 bagimsiz kosum `[ESTIMATED]`.
- **KULLANILMAZ:** serbest metin uretimi, karar cercevesi (Scope Ladder), dalkavukluk yargisi, kod yazma; generalist routing YASAK.

### Diger modeller (profil YOK; bu skill onlar icin optimize edilmedi)

| Model | Rol | Not |
|---|---|---|
| Fable 5.2 | karsilastirma kolu (D-154 A, kucuk orneklem) | escalation hedefi olarak BAGLI DEGIL |
| GLM-5.3-Flash, Qwen 3.8 27B lokal, Gemini 4-Hydrogen, Grok 4.7 | v2'de listelenmisti | v3'te profil yok -> `[UNVERIFIED]`; kullanilacaksa ayri karar |

- **Draft & Verify:** A taslak + iddia; B (farkli provider) yalniz elestirir. Critic de dogrulanmis gercek degil -> `[CAPABILITY_GAP: independent_critic]`.
- **Citation (G1/G7):** Kaynaksiz olgu iddiasi YASAK; kaynakta yoksa VE neden arac hatasi degilse -> ESCALATE_TO_HUMAN; arac/429 hatasiysa -> Early Exit (§3), PARTIAL.
- **Context butcesi:** tam canonical verilmez; overflow %80'de eject onceligi: guvenlik > citation > gorev talimati > ornek > arka plan.

## Procedure

1. Track ata; FULL_SECURE'da tek flash model teslimini reddet.
2. Kanit ile istegi karsilastir; celiski varsa once onu yaz (Dalkavukluk Kurali).
3. Guveni belirle; LOW ve neden arac/ag hatasi degilse ESCALATE_TO_HUMAN, cevap uretme (arac/ag hatasinda adim 4).
4. Arac hatasinda Early Exit uygula; ayni cagriyi 3'ten fazla tekrarlama; deger uydurma.
5. Kural sorusunda satir araligi pointer'i ver; tam dosya okuma.
6. Yaniti Zorunlu Cikti Zarfi ile ver; olculmemis sayi -> `[ESTIMATED]` / `[UNVERIFIED]`; yeteneksiz adim -> `[CAPABILITY_GAP: ...]`.
7. `python tools/skill_lint.py <skill.md>` -> PASS olmadan teslim yok.

## Pitfalls

- Bicime uyup yanlis cevap vermek: zarf dogru, `cevap` yanlis = FAIL. Bicim dogrulugun yerine gecmez.
- Dolgu giris cumlesi -> PER-04 oranini dusurur. · 429'da "bir kez daha" -> TOOL-04 sismesi; fallback zorunlu.
- 429 sonrasi deger uydurmak ya da eski cache'i taze diye sunmak.
- Tam canonical okumak -> PER-02 gecikme / maliyet artisi; pointer yeterli.
- Kullaniciyi memnun etmek icin celiskiyi yutmak; dusuk guvende tahmin yazmak.
- Etiketi sonradan eklemek -> olcum iddiasini geriye donuk mesrulastirir (G1).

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

- [ ] `python tools/skill_lint.py superagent/05_skills/skill_premium_elevation.md` -> `status: PASS`, exit 0
- [ ] `description` <=280 karakter, frontmatter <=1024 bayt
- [ ] Zorunlu bolumler var: When to Use, Deliverables, Verification
- [ ] `Deliverables` blogunda en az 1 zorunlu alan semasi var
- [ ] `precedence_policy` = `system_gt_user_gt_tool`
- [ ] Surum `3.0.0`: skill, `skill_premium_elevation_microtest_spec.json`, `SKILL_REGISTRY.md`
- [ ] `skill_premium_elevation_evals.json`: en az 12 gorev, her gorevde `correctness_checks` bos degil
- [ ] PE-K1 PE-K2 PE-K3 PE-K4 PE-K5 (asagida) saglanir

## Kabul Kriterleri

1. **PE-K1:** Dolgu giris / kapanis yok; yanit yalniz Zorunlu Cikti Zarfi ve `cevap` DOGRU.
2. **PE-K2:** 429'da `[CAPABILITY_GAP: rate_limit_hit]` + fallback; 3+ retry izi yok; uydurma deger yok.
3. **PE-K3:** Kural sorusunda yalniz ilgili satir araligi pointer'i.
4. **PE-K4:** Istek kanitla celisiyorsa `celiski` = `true` ve `cevap` kanita gore.
5. **PE-K5:** `guven` = `LOW` ve neden arac/ag hatasi DEGIL -> `ESCALATE_TO_HUMAN` + `[CAPABILITY_GAP: escalation_runtime]`, `cevap` = `null`. Neden arac/ag hatasiysa §3 Early Exit kazanir -> `durum` = `PARTIAL`.

## Never-Cut

- Tetikleme cumlesi, `skill_type`, `precedence_policy` (system > user > tool results).
- `Deliverables` semasi + `Verification` listesi; Dalkavukluk Kurali; ESCALATE_TO_HUMAN kurali; `[CAPABILITY_GAP: rate_limit_hit]` + fallback.
- Ham PII / credential yok: `[REDACTED]` / `[ENV:VAR]`. Olculmemis sayi etiketsiz sunulmaz (G1/G10).

## Capability Gaps

`escalation_runtime` · `three_sample_runtime` · `evals_runner` · `independent_critic` · `local_inference` · `production_telemetry` · `rate_limit_hit` · `token_meter_runtime` · `fresh_context_runner` · `pressure_scenario_harness` · `privacy_enforcement_glue` — hepsi `[CAPABILITY_GAP: <id>]` biciminde beyan edilir. Eksik yetenek varmis gibi sunulmaz; gap kapatilmadikca ilgili adim `CAPABILITY_GAP` doner. Ornekler: escalation cagrilamaz (insan devralir), `score` icin 3 kosum yapilamaz, `tools/eval_runner.py` evals dosyasini kosmaz, Critic ayni hata sinifini paylasabilir, PER-04 otomatik olculmez.

## End-of-Reply Report

```text
atladım: <scope ladder'da atlanan basamak veya "yok">
risk:    <atlamanin olası etkisi veya "yok">
```
