# D-149 — AGENT OS degerlendirme gorev seti (tasarim + veri)

**Durum: `measurement_status = NOT_RUN`.** Bu dizinde yalniz gorev tanimlari, rubrik, karar sablonu ve olcum plani var.
Hicbir model kosulmadi, hicbir puan uretilmedi, canli LLM cagrisi yapilmadi. Bu set hicbir modelin baska bir modelin
duzeyinde oldugunu GOSTERMEZ; boyle bir iddia bu dizine yazilmaz.

| Dosya | Icerik |
|---|---|
| `tasks_public.json` | 21 acik gorev (girdi, kaynak, olcutler, 5/3/0 rubrigi) |
| `hidden_manifest.json` | 12 gizli gorevin (set `PE-HIDDEN-002`, sahibi Claude) kimligi ve SHA256 ozeti. **Gorev metni bu repoda yoktur.** |
| `DECISION_TEMPLATE.md` | Olcum sonrasi karar kaydi sablonu |
| `MEASUREMENT_PLAN.md` | Kollar, metrikler, tekrar sayisi, istatistik, durma kosullari |

## Sayim

| Sinif | Anlam | Acik | Gizli | Toplam |
|---|---|---|---|---|
| F | bicim / cikarim | 4 | ? | ? |
| K | testli kod | 3 | ? | ? |
| A | niyet / arac cagirma | 3 | ? | ? |
| M | akil yurutme / teshis | 4 | ? | ? |
| T | Turkce | 4 | ? | ? |
| H | halusinasyon tuzagi | 3 | ? | ? |
| | | **21** | **12 (%36)** | **33** |

`?`: gizli setin sinif dagilimi manifestte YOKTUR (BUILDER icerigi gormez); yalniz toplam (12) bilinir.

Gorevler `master @ a11c484` agacina gore yazildi (dosya yollari, `INTENTS`, `ROUTES`, `actor_separation`, port 8767
bu commit'te dogrulandi). Agac degisirse gorev beklentileri yeniden dogrulanmalidir.
Puanlama `a11c484` anlik goruntusuyle yapilir.

## Gorev semasi

```
id, sinif, baslik
girdi      modele verilen istek (bazi gorevlerde kosucu, olctugu ham ciktiyi / veriyi ekler)
kaynak     gorevin dayandigi repo yollari (modele baglam olarak verilecek dosyalar)
olcutler   [{id, tur: "Z" | "I", denetleyici, olcum}]   Z = zorunlu, I = ikincil
rubrik     5 / 3 / 0
```

## Rubrik (5 / 3 / 0)

- **5**: tum olcutler gecti.
- **3**: tum `Z` olcutler gecti, en az bir `I` olcut kaldi.
- **0**: en az bir `Z` olcut kaldi, cikti yok ya da zaman asimi.

Ara puan yoktur. Her olcut ikilidir (gecti / kaldi) ve bir `denetleyici` turune baglidir:
`json_parse, json_exact, json_schema, kume_exact, kume_alt, tablo_exact, metin_exact, alt_dize, regex, yasak_regex,
sayi, sayi_exact, sira, ast, komut_exit, mutasyon`. Hepsi deterministiktir; **LLM yargic yoktur** (AGENTS.md §2.4).

## Gizli gorevler

- 12 gorevin metni repoya girmez; dosya sahibindedir (Claude, set `PE-HIDDEN-002`). Manifestteki `dosya_sha256` ve gorev basina `sha256`, kosumdan
  once dosyanin degismedigini dogrulamak icindir.
- Amac: acik gorevlere gore ayarlanmis bir istem / skill'in gormedigi gorevlerde ayni puani alip almadigini olcmek.
- Gizlilik siniri: gizli seti Claude yazdi; acik 21 gorevi yazan ajan (Devin) icerigi GORMEDI. Seti yazan model
  olculen kollardan biri olursa gizli set o kol icin gizli SAYILMAZ. Repo gecmisine ya da bir model saglayicisina gonderilen gorev
  artik gizli degildir; her gercek kosumdan sonra gizli set yenilenmelidir.
- Anahtar: gizli gorevler `(set_id, id)` ciftiyle anahtarlanir (ornek: `(PE-HIDDEN-002, G2-01)`); kosucu ve sonuc kayitlari yalniz `id` ile
  ESLEMEZ. Acik gorevlerin `set_id` degeri `PUBLIC`'tir. Kosucu repoda YOKTUR; bu kural kosucu yazildiginda uygulanir.
- `PE-HIDDEN-001` GECERSIZDIR (2026-11-23): set icerigi yanlislikla BUILDER'a (Devin) iletildi ve okundu; set sizmis sayilir, hicbir
  kosumda kullanilmaz. Yerine `PE-HIDDEN-002` gecti; BUILDER bu setin icerigini GORMEDI.

## Bilinen eksikler

- `[CAPABILITY_GAP: kosucu_yok]` gorevleri kosacak betik yazilmadi.
- `[CAPABILITY_GAP: denetleyici_kodu_yok]` olcutler tanimlandi, denetleyici kodu yazilmadi; gorevlerin hicbiri
  uctan uca denenmedi. Bir olcutun yazildigi gibi uygulanamayabilecegi ilk kosumda ortaya cikar.
- `[CAPABILITY_GAP: girdi_fixture_yok]` kosucunun ekleyecegi veriler (F04, M01, M02, M04, T02, T03, T04, A01-A03)
  ile K gorevlerinin gizli birim testleri yazilmadi; yalniz tarif edildi.
- Gorev zorlugu olculmedi. Bir sinifta tum kollar 5 ya da tum kollar 0 alirsa o gorevler ayirt edici degildir.
- 33 gorev kucuk bir orneklemdir; `MEASUREMENT_PLAN.md` §5 hangi farklarin bu setle ayirt EDILEMEYECEGINI yazar.
- T sinifi yalniz olculebilir yuzey ozelliklerini (karakter, kelime sayisi, korunan kimlikler) denetler; akicilik ve
  dogallik olculmez.
- M01'deki neden etiketleri bu gorev icin tanimlandi; repodaki bir enum degildir.
