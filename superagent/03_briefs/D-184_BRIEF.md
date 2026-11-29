# D-184 BRIEF — DIS MODEL IDDIALARININ DOGRULAMA KAPISI

**Karar:** D-184 · **Faz A yazari:** ARCHITECT (claude-opus-5) · **Tarih:** 2026-11-26
**Tur:** Kayit. Kod uretilmez, mevcut hicbir satir silinmez.

---

## 0. Neden

Disaridan gelen bir model karsilastirma raporu (ChatGPT uretimi, "ASAMA 0 — Dogrulama Kapisi") bagimsiz denetimden gecirildi. Sonuc:

- On dort iddiadan **ona**si birincil kaynakla **dogrulandi**.
- Biri (**C11**, Astra'da 272K uzeri fiyat kademesi) **curutuldu** — resmi fiyat sayfasinda duz tarife var; 3x carpani Ultrafast servis katmanina ait, baglam kademesine degil.
- Biri (**C12**, Astra bilgi kesme tarihi) "dogrulanamadi" diye yazilmis, oysa resmi dokumanda mevcut: **2026-05-18**.
- Ikisi (**C13, C14**) ucuncu taraf/blog, dogrulanmadi.
- Raporun ust tablosu uc modele de "Dogrulandi / guven 90-85" demis; ayni raporun kendi notu bu satirlarin **"VENDOR IDDIASI"** oldugunu soyluyor. **Bagimsiz dogrulanmis sifir satir.**

Bu karar, dogrulanmis olani kayda gecirir, dogrulanmamisi karantinaya alir, ve hata desenlerini ledger'a yazar.

**Ayrica:** depoda `UNVERIFIED_CLAIMS.md` mevcut, kurallari yazili ve **sifir girdi** iceriyor. Mekanizma kurulmus, isletilmemis. Bu karar onu ilk kez isletir.

---

## 1. Kapsam — YALNIZ EKLEME

| Yol | Islem | Limit |
|---|---|---:|
| `tools/models_registry.json` | `verified_specs` anahtari EKLENIR; mevcut `models` dizisi **bayt duzeyinde korunur** | 60 |
| `UNVERIFIED_CLAIMS.md` | dosyanin kendi formatinda 4 satir eklenir (append-only) | 40 |
| `MEMORY.md` | `## SESSION_ONLY` **ONCESINE** iki bolum eklenir | 60 |
| `scripts/office_verifier_d184.ps1` | D-139 sablonundan `D-139 -> D-184`, bayt-esit | 115 |

**KRITIK:** `MEMORY.md`'nin son bolumu `## SESSION_ONLY (oturum sonunda silinir)`. Dosyanin sonuna ekleme yapilirsa kayitlar oturum sonunda **silinir**. Yeni bolumler bu capanin oncesine girer ve `SESSION_ONLY` son bolum olarak kalir.

### Kapsam DISI
`scripts/**` (verifier haric) · `tools/**` (registry haric) · `superagent/05_skills/**` · `superagent/00_charter/**` (DECISION_LOG Faz C haric) · `office3d/**` · `ci_regression.txt`

---

## 2. Icerik kaynagi

Uc modelin spec'leri **birincil resmi kaynaktan**, URL ve erisim tarihiyle:

| Model | Kaynak |
|---|---|
| `gpt-6.2-astra` | developers.openai.com/api/docs/models |
| `claude-fable-5-2` | platform.claude.com/docs/en/models/fable-5-2/overview |
| `deepseek-flash` | api-docs.deepseek.com/quick_start/pricing/ |

DeepSeek'in bilgi kesme tarihi saglayici tarafindan yayimlanmadigi icin `null` — **tahmin yazilmaz**.

---

## 3. Olcum siniri bulgusu (MEMORY.md'ye girer)

`tasks_public.json` **21 gorev** -> Wilson yari-genisligi p=0.5'te **±21 pp**; gizli setle birlikte 33 gorevde **±17 pp**. Disaridan onerilen %5 non-inferiority marji icin kol basina **~385 gorev** gerekir (n = 1.96²·0.25/0.05²).

**Sonuc: mevcut gorev setiyle model KARSILASTIRMASI yapilamaz.** Set yalniz **regresyon tespiti** icin yeterlidir. Bu, D-176'nin kapsamini dogrudan etkiler.

---

## 4. TRAP listesi

- **TRAP-A** — Hicbir mevcut satir silinmez, degistirilmez. Yalniz ekleme.
- **TRAP-B** — `MEMORY.md`'de `## SESSION_ONLY` **son bolum olarak kalmalidir**.
- **TRAP-C** — `models` dizisindeki iki mevcut kayit aynen korunur; yeni spec'ler ayri `verified_specs` anahtarina girer (sema karisimi yok).
- **TRAP-D** — Kaynaksiz tek bir sayi yazilmaz. Yayimlanmamis alan `null`, tahmin degil.
- **TRAP-E** — Ucuncu taraf/blog iddialari `models_registry.json`'a GIRMEZ; `UNVERIFIED_CLAIMS.md`'ye gider.
- **TRAP-F** — `scripts/` altinda yalniz `office_verifier_d184.ps1`.

---

## 5. Kabul kriterleri

1. Uc dosyanin her birinde **mevcut bos olmayan her satir aynen duruyor** (komut + cikis koduyla raporlanir).
2. `models_registry.json` gecerli JSON; `models` dizisi hala tam olarak `deepseek-v4.1-flash-free` ve `gpt-6-luna` iceriyor.
3. `MEMORY.md`'de `## SESSION_ONLY` son bolum.
4. `UNVERIFIED_CLAIMS.md`'deki 4 satir dosyanin kendi format sozlesmesine uyuyor (`[ISO8601] ... | provenance: ... verified=False`).
5. `office_verifier_d184.ps1` sablonla bayt-esit (`verifier_copy_check.py` PASS).
6. `git diff --numstat origin/master...HEAD` ciktisinda **icerik satiri silinmemis**; tek izinli silme `tools/models_registry.json`'un **JSON kapanis parantezi satiri** (`]}`) olabilir — bkz. §7 errata.
7. Limitler asilmadi.

---

## 6. BEYAN — bagimsiz review yok

Bu kararin icerigini ARCHITECT uretti ve **bu turda bagimsiz reviewer YOKTUR** (BUILDER'in haftalik kotasi doldu). Bu, D-167 O-2 / D-168 / D-170 / D-171 / D-172 / D-178 / D-182 ile devam eden ayni kusurun **en siddetli hali**: yazar = builder = reviewer.

**Azaltim:** karar yalnizca EKLEME yapar, hicbir mevcut satiri degistirmez, kod uretmez, korunan yola dokunmaz. Hata halinde geri alma maliyeti = tek commit revert.

**COMMITTER'a oneri:** bagimsiz reviewer erisilebilir olana kadar merge'i beklet. Kapi `KRITIK_REVIEWER` sarti aramayacak (korunan yol yok), yani kapi bu karari **teknik olarak gecirir** — ama gecirmesi, incelendigi anlamina gelmez.

---

## 7. FAZ A-2 ERRATA — 2026-11-26 (kabul kriteri 6)

**Kusur:** Kriter 6 "silme sayisi 0" diyordu. Bu sart **ulasilamazdir**: bir JSON nesnesine yeni anahtar eklerken kapanis parantezi satirina dokunmamak mumkun degildir. Spec, gerceklikle temas edince tutmadi.

**Olculen (diff):** `tools/models_registry.json` icin `23 ekleme / 1 silme`. Silinen tek satir:

```
-]}
+ ],
+ "verified_specs": [ ... ]
+ ]}
```

Iki mevcut kayit (`deepseek-v4.1-flash-free`, `gpt-6-luna`) diff'te **baglam satiri** olarak gorunur — degismemistir. **Icerik kaybi sifir.**

**Duzeltilen kriter:** icerik satiri silinmemeli; JSON kapanis parantezi satirinin yeniden yazilmasi izinlidir ve raporda diff ile gosterilir.

**Diger uc dosya** (`MEMORY.md`, `UNVERIFIED_CLAIMS.md`, ve brief/allowlist) icin silme **0**'dir ve 0 kalmalidir — oralarda yapisal zorunluluk yok.
