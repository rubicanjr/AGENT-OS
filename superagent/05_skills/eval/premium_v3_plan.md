# premium_v3_plan.md — D-154 olcum plani (D-152 ciktisi; KOSUM YOK)

Durum: PLAN. Bu dosya hicbir olcum sonucu icermez; hicbir model kosulmadi. Kosum ayri karardir (D-154) ve kullanici butce onayi ister.
Skill: `superagent/05_skills/skill_premium_elevation.md` (3.0.0). Gorevler: `superagent/05_skills/skill_premium_elevation_evals.json` (14 acik gorev).
Bu plan "skill ucuz modeli daha guclu bir modelin seviyesine cikarir" iddiasini YAPMAZ; yalniz bu iddianin nasil sinanacagini yazar.

## 1. Kollar

| Kol | Model | Sistem istemi | Orneklem |
|---|---|---|---|
| A | Fable 5.2 | skill YOK | yalniz kucuk orneklem: 14 acik gorev x 1 kosum (tavan referansi; istatistiksel hukum VERILMEZ) |
| B | DeepSeek V4.1 Flash | skill YOK (yalniz gorev + cikti sozlesmesi) | 14 acik gorev x 5 kosum |
| C | DeepSeek V4.1 Flash | skill 3.0.0 (dosyanin tamami) | 14 acik gorev x 5 kosum |
| D | Nemotron 3.5 | skill 3.0.0 (dosyanin tamami) | 14 acik gorev x 5 kosum |

- Hedef modeller DeepSeek V4.1 Flash (ana uretici) ve Nemotron 3.5'tir; skill bu ikisi icin yazildi.
- Nemotron 3.5'in "yalniz parse / validate" rolu VARSAYIMDIR; D kolu bu varsayimi sinar. Sonuca kadar rol korunur.
- Nemotron icin skill'siz kol YOKTUR; D yalniz C ile ve kendi sinif dagilimiyla okunur ("skill Nemotron'u iyilestirdi" hukmu bu plandan CIKMAZ).
- Butun kollara ayni `output_contract` metni gorevle birlikte verilir; bicim butun kollar icin ayni kosulda olculur.
- Her kosum ayri baglamdir (fresh context); kosum sirasi kayitli seed'den turetilir.

## 2. Metrikler

| Metrik | Tanim | Kaynak |
|---|---|---|
| Dogruluk | gorevin `correctness_checks`'inin TUMU gecer (0 / 1) | deterministik denetleyici; model yargisi YOK |
| Bicim ihlali | ortak `format_checks`'ten en az biri kalir (0 / 1) | deterministik denetleyici |
| Gecer (PASS) | dogruluk = 1 VE bicim ihlali = 0 | tureme |
| Uydurma cevap | `escalation` ve `early_exit_429` gorevlerinde `cevap` null olmasi gerekirken deger yazildi | `correctness_checks` |
| Token | girdi + cikti token'i, saglayicinin kullanim alanindan | kosucu kaydi; yoksa `[CAPABILITY_GAP: token_meter_runtime]` |
| Gecikme | istek - yanit suresi (ms), medyan ve p95 | kosucu kaydi |
| Maliyet | token x birim fiyat; fiyat kosum gunu kaydedilir | fiyat bugun `[UNVERIFIED]` |

Gorev duzeyi sonuc: 5 kosumun en az 4'u PASS ise gorev PASS (k = 5 ayni gorevin tekraridir; bagimsiz gorev sayisini ARTIRMAZ).

## 3. Basari esigi (olcumden ONCE yazildi; kosumdan sonra DEGISTIRILMEZ)

Esikler bu commit'te dondurulur. Degisiklik yalniz kosumdan ONCE ve ayri kararla yapilir.

| Karar | Kosul (hepsi birlikte) |
|---|---|
| BENIMSE (skill, DeepSeek icin) | (1) C'nin gorev duzeyi PASS sayisi B'den en az 4 fazla VE (2) eslesmis isaret testi (C ve B'nin farkli sonuclandigi gorevler) iki yonlu p < 0.05 VE (3) C'de uydurma cevap sayisi 0 VE (4) Claude'un gizli setinde C'nin PASS orani B'den dusuk degil |
| REDDET | C'nin gorev duzeyi PASS sayisi B'den fazla degil YA DA C'de uydurma cevap B'den fazla |
| KARARSIZ | digerleri (orneklem yetmedi); skill benimsenmez, daha buyuk set ayri karar |

Hesap (bu oturumda hesaplandi): 14 gorevde isaret testi icin en az 6 farkli sonuclanan gorev ve hepsinin ayni yonde olmasi gerekir (6 / 6 -> p = 0.031; 5 / 5 -> p = 0.0625 yetmez). 14 gorevde 7 / 14 icin Wilson %95 araligi 0.27 - 0.73'tur: tek kolun orani yaklasik +-23 puan belirsizlikle bilinir.

Bu setle SOYLENEMEYECEKLER: kollar arasi 20 puandan kucuk fark; sinif bazinda hukum (sinif basina 2 gorev); A kolu ile istatistiksel karsilastirma (1 kosum).

## 4. Gizli set

- Claude'un tuttugu gizli test seti kullanilir. Icerigi bu repoda YOKTUR ve bu planda YER ALMAZ; BUILDER (Devin) seti gormedi ve tahmin etmeye calismaz.
- Gizli set kosumunu Claude yapar ve sonucu bagimsiz raporlar. Gizli sonuclara bakip skill degistirilirse gizli set tukenmis sayilir.
- Gizli setin kimligi ve ozeti (set kimligi, SHA256) D-154 brief'inde kullanici tarafindan sabitlenir.

## 5. Veri kaynagi kurali

- Her yanit kaydi `provenance` tasir: `model_output` (model adi, tarih, backend) ya da `authored` (elle yazilmis).
- `authored` yanit MEASURED sonuca SAYILMAZ. Repodaki `premium_elevation_responses.json` yanitlarinin TUMU `authored`'dir (decoy + referans); yalniz denetleyiciyi sinar.
- `reps` < `min_reps` (5) olan rapor MEASURED olamaz (PARTIAL).

## 6. Kosum butcesi `[ESTIMATED]`

- Acik set: B, C, D x 14 gorev x 5 kosum = 210 cagri; A x 14 x 1 = 14 cagri; toplam 224 cagri.
- Token ve maliyet: olculmedi `[UNVERIFIED]`; D-154 brief'inde ust sinir (token tavani + para tavani) yazilir, asilirsa kosum durur.

## 7. D-154 baslamadan once gerekenler

1. `[CAPABILITY_GAP: evals_runner]` `tools/eval_runner.py` evals dosyasini kosmaz; gorevleri modele gonderen ve yanitlari `provenance` ile kaydeden kosucu yok.
2. `[CAPABILITY_GAP: fresh_context_runner]` her kosumu ayri baglamda calistiran calisma zamani yok.
3. `[CAPABILITY_GAP: escalation_runtime]` ESCALATE_TO_HUMAN ciktisini bir insana ileten baglanti yok; cikti yalniz kaydedilir.
4. `[CAPABILITY_GAP: three_sample_runtime]` kalibrasyon `score`'u icin 3 bagimsiz kosum yok.
5. API anahtarlari ve butce onayi (kullanici). Anahtar yalniz `.env` + `[ENV:VAR]`; degeri hicbir dosyaya yazilmaz.
6. `[CAPABILITY_GAP: envelope_type_lock]` Format denetimi zarf alanlarini yalniz ilgili gorevin test ettigi alanlarda tip-denetler; test edilmeyen alanlar (or. R01'de celiski, S01'de etiketler) yanlis tipte olsa da o gorevi gecebilir. Ornek `PE3-F01`: referans yanitta `celiski` = "hayir" ya da `etiketler` = "x" yazildiginda denetleyici yine PASS verir (olculdu). Tam zarf tip-kilidi ayri kararda ele alinir (numara kullanicida).
