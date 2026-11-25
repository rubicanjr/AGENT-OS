# D-181 BRIEF — BAYAT BOLGE DENETIMI (SALT-OKUR)

**Karar:** D-181 · **Faz A yazari:** ARCHITECT (claude-opus-5) · **Tarih:** 2026-11-25
**Tur:** Denetim. Kod uretilmez, dosya silinmez, hicbir mevcut dosya degistirilmez.
**Reviewer:** korunan yola dokunulmadigi icin `devin-separate-session` OLABILIR.

---

## 0. Amac

Deponun **uzun suredir degismemis** bolgelerini denetlemek. Bu bolgeler hic incelenmedi ve incelenmeme sebebi yapisal:

> Inceleme kapsami = PR diff'i. Diff'e girmeyen dosya hic incelenmez — ve degismedigi icin "sorunsuz" gorunur.

Bugune kadarki butun bagimsiz incelemeler (Claude ve GPT-6.2 Astra dahil) `origin/master...HEAD` uzerinde kosdu. Astra'nin iki temasi `superagent/05_skills/**` (D-160) ve `scripts/office_verifier_*.ps1` (D-161) idi. Bayat bolgelere **hic bakilmadi**.

---

## 1. ONEMLI: bayatligi NASIL olceceksin

**Dosya gezgini tarihleri OneDrive esitleme damgasidir, git gercegi DEGILDIR.** Kullan:

```
git log -1 --format=%cI -- <yol>
```

Her yol icin son commit tarihini bu komutla olc. ARCHITECT'in asagida verdigi klasor listesi **gezginden okunmustur ve dogrulanmamistir** — kendi olcumunu yap, listeyi aynen kabul etme. Fark bulursan rapora yaz.

**Esik:** son commit **2026-11-10**'dan eskiyse bayat sayilir.

### ARCHITECT'in dogrulanmamis adayi (gezginden)
`01_architecture`, `07_multimodal_integrations`, `08_lead_generation_teams`, `09_tests_qa_release`, `10_operations_runbooks`, `11_delivery_packages`, `logs`, `05_skill_registry`, `README.md` — hepsi 5 Kasim gorunuyor.
Yari bayat: `02_ai_gateway`, `06_multi_agent_swarm`, `09_visualization` (17 Kas), `07_eval`, `manifests` (18 Kas).

---

## 2. Bulgu siniflari — mekanik, yorum degil

Her bulgu bir sinif kodu tasir ve **komut + cikis kodu** ya da **yol:satir** ile kanitlanir. Kanitsiz bulgu rapora GIRMEZ.

| Kod | Tanim | Nasil olculur |
|---|---|---|
| **C1 KODDA_KARSILIK_YOK** | Belge bir bileseni/sozlesmeyi tanimliyor, kodda izi yok | Belgenin tanimlayici anahtar sozcuklerini (alan adlari, sabit isimleri) `scripts/ tools/ office3d/ .github/` altinda ara. Sifir eslesme → C1. Aranan sozcukleri rapora yaz. |
| **C2 KARARSIZ** | Dosyaya bagli hicbir D-xxx karari yok | `grep -c '<dosya adi>' superagent/00_charter/DECISION_LOG.md` = 0 → C2 |
| **C3 IKIZ** | Iki yol ayni konuyu kapsiyor, hangisi gecerli belirsiz | Bilinen adaylar: `07_eval` ⇄ `05_skills/eval`, `05_skill_registry` ⇄ `05_skills`. Her ikisinin dosya listesini ve son commit tarihini ver. |
| **C4 CELISKI** | Iki belge ayni sey icin farkli deger soyluyor | Her iki yeri `yol:satir` ile goster |
| **C5 OLU_ATIF** | Belge var olmayan bir yola atif yapiyor | Atfi cikar, `git ls-files` ile yoklugunu dogrula |
| **C6 BAYAT_SURUM** | Dosyadaki surum/tarih deponun gercegiyle celisiyor | Dosyadaki ifade + gercek deger, ikisi de yol:satir |

---

## 3. Siniflandirma — her bayat klasor icin tek etiket

| Etiket | Kosul |
|---|---|
| `[CANLI]` | Kodda karsiligi var **ve** en az bir D-xxx karari ona bagli |
| `[SPEC_ONLY]` | Belge tutarli ama kodda karsiligi yok (C1) |
| `[OLU]` | C1 **ve** C2 birlikte: ne kod var ne karar |
| `[IKIZ]` | C3; hangi tarafin gecerli oldugu belirtilir |

Etiket **gerekce + kanitla** verilir. Tahminle etiket yok.

---

## 4. Ozel olarak bakilacak iki soru

**S1 — 11 STAGE boru hatti.** `superagent/01_architecture/superagent_architecture.md` icinde STAGE 0 … 7 (+8–12) tanimli. ARCHITECT bugun olctu: `tools/` altindaki 27 Python dosyasinda stage'lerin tanimlayici sozcuklerinin **hicbiri** yok (`semantic_cache`, `similarity_score`, `hit_count`, `written_at`, `source_track`, `SEC-FLAG`, `redact`, `provenance`, `trust_tier`, `access_status`, `confidence`, `consensus`, `citation`, `FULL_SECURE` → sifir eslesme).
**Bu olcumu bagimsiz tekrarla** ve `scripts/` ile `.github/` altini da tara. Sonucu sayiyla raporla. STAGE 0–7'nin her biri icin ayri satir: hangi sozcuk arandi, kac eslesme.

**S2 — Hangi acik bulgular bu bolgelerde duruyor.** `superagent/manifests/open_findings_register.json` ve `ROADMAP_EXECUTION_PLAN.md` icindeki OF kayitlarini oku. Bayat klasorlere bagli olanlari listele (OF-002, OF-009 adaydir ama **dogrula**).

---

## 5. Cikti

**Tek dosya:** `superagent/04_docs_memory_context/BAYAT_BOLGE_DENETIMI.md` (limit **350** satir)

Sirasiyla:
1. **Olcum ozeti** — kac yol tarandi, kaci bayat cikti, esik tarihi, kullanilan komut
2. **Bayatlik tablosu** — yol · son commit (`%cI`) · gezgin tarihi farkli mi · etiket
3. **Bulgu tablosu** — sinif kodu · yol:satir ya da komut+exit · tek cumlelik tanim
4. **S1 tablosu** — STAGE 0–7, aranan sozcuk, eslesme sayisi
5. **S2 listesi** — bayat bolgelere bagli acik OF kayitlari
6. **Oneri sutunu** — her bayat klasor icin: `TUT` / `KUCULT` / `KAPSAM_DISI_ONER` + tek cumlelik gerekce. **Oneri baglayicidir DEGIL**; karar ARCHITECT + kullanicidadir.
7. `[OLCULEMEDI]` ve `[CAPABILITY_GAP]` beyanlari

---

## 6. TRAP listesi

- **TRAP-A** — Hicbir mevcut dosya degistirilmez, silinmez, tasinmaz. Yalniz rapor uretilir.
- **TRAP-B** — Gezgin/dosya sistemi tarihi kanit DEGILDIR. Bayatlik yalniz `git log` ile olculur.
- **TRAP-C** — Puan verilmez, nitel derece verilmez. Etiketler C1–C6 ve `[CANLI]/[SPEC_ONLY]/[OLU]/[IKIZ]` ile sinirlidir.
- **TRAP-D** — `superagent/05_skills/eval/hidden_manifest.json` ACILMAZ. Varligi ve boyutu disinda hicbir sey okunmaz.
- **TRAP-E** — `superagent/00_charter/**` ve `superagent/05_skills/**` korunan yoldur: OKUNABILIR, DEGISTIRILEMEZ. Rapora dokunmalari bu kararin kapsamini degistirmez.
- **TRAP-F** — Kanitsiz bulgu yazilmaz. Her satirda ya `yol:satir` ya `komut + cikis kodu`. Sifir eslesme de bir olcumdur ve komutuyla yazilir.
- **TRAP-G** — Bu brief'in §1'deki klasor listesi **dogrulanmamistir**. Kendi olcumunu yap; listeyle celisirse celiskiyi rapora yaz, listeye uydurma.
- **TRAP-H** — `office_events.jsonl` staged edilmez.

---

## 7. Kabul kriterleri

1. Rapor var, 350 satirin altinda, olculen satir sayisi raporda.
2. Bayatlik `git log -1 --format=%cI` ile olculdu; komut raporda.
3. ARCHITECT'in dogrulanmamis listesi ile olculen liste karsilastirildi; fark varsa yazildi.
4. Her bulgu bir sinif kodu (C1–C6) ve bir kanit tasiyor.
5. Her bayat klasor tek bir etiket aldi, gerekcesiyle.
6. S1 tablosu STAGE 0–7 icin tam; her satirda aranan sozcuk ve eslesme sayisi.
7. S2 listesi acik OF kayitlarina `yol:satir` ile bagli.
8. `git diff --name-only origin/master...HEAD` yalniz uc dosya gosteriyor (rapor + REPORT + qa json).
9. Model kimligi raporda.

---

## 8. Durma kosullari

- Bir dosyayi okumak icin korunan yola yazmak gerekiyor
- Limit asilacak
- Model kimligi degisti
- Brief ile depo celisiyor (ozellikle §1 listesi)
- Bir bulgu icin kanit uretilemiyor — **o bulguyu yazma, rapora `[KANIT_YOK]` olarak gecir**

Durmak basarisizlik degildir.

---

## 9. Beyan

Bu denetimin amaci **silmek degil, gormek**. `[OLU]` etiketi bir dosyanin silinecegi anlamina gelmez; kapsam karari ayridir ve kullanicinindir. Bugune kadar bu bolgelere bakilmamis olmasi bir ihmal degil, inceleme yonteminin yapisal sonucudur — ve bu karar o kor noktayi bir kez kapatir, kalici olarak degil.
