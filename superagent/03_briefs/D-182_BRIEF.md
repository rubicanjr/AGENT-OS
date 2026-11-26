# D-182 BRIEF — BRIEF ON KONTROLU (`tools/brief_precheck.py`)

**Karar:** D-182 · **Faz A yazari:** ARCHITECT (claude-opus-5) · **Tarih:** 2026-11-25
**Reviewer:** korunan yola DOKUNULMAZ -> `devin-separate-session` OLABILIR.

---

## 0. Neden

Faz B'nin bes denetim araci var (`review_precheck`, `limit_scan`, `verifier_copy_check`, `yerel_kapi`, `teslim_plan`). **Faz A'nin sifir.** Brief yaziliyor ve hicbir makine ona bakmadan BUILDER'a gidiyor.

D-171 O-1 bunu kaydetti: *"Faz A'yi olcen yerel arac YOK — uc kusurun ucu de yerel yakalanamadi."* D-172 O-1 guvenlik duzleminde tekrarladi. ROADMAP'te **OF-016**.

2026-11-25 gecesi BUILDER **uc kez** brief kusuru yuzunden durdu. Bu aracin yakalayacagi kusurlar, gercek olaylardan turetilmistir — her kontrolun altinda hangi olayda dogdugu yazilidir.

**Bu arac brief'i onaylamaz.** Mekanik olarak yanlis olani bulur; dogru olani soylemez.

---

## 1. Kapsam

### Uretilecek
| Yol | Limit |
|---|---:|
| `tools/brief_precheck.py` | **280** |

Stdlib-only. **SALT-OKUR.** `subprocess` YALNIZ `git` okuma komutlari icin (`ls-tree`, `rev-parse`, `grep`, `log`); dosya yazma, ag erisimi, `os.environ` okumasi YOK.

### Kapsam DISI
- `scripts/**` DEGISMEZ (korunan yol; bu kararin ona dokunmamasi **tasarim hedefidir**).
- `scripts/ci_regression.txt`'e ekleme **YAPILMAZ** -> `[CAPABILITY_GAP: brief_precheck_ci_disi]` beyan edilir. CI'a baglanmasi ayri bir mikro karardir.
- `ci_gate.py`'nin kontrol mantigi **TEKRARLANMAZ** (D-167 dersi). Bu arac brief metnine bakar, karara degil.

---

## 2. Kontroller — K1..K6

Kullanim: `python3 tools/brief_precheck.py <brief_yolu> [--dal <dal_adi>]`
`--dal` verilmezse `origin/master` tabanli kontrol yapilir.

**K1 — Anilan yol uzakta var mi**
Brief metnindeki her depo-ici yolu cikar (`backtick` icindeki ya da `superagent/`, `tools/`, `scripts/`, `office3d/`, `.github/` ile baslayan). Her biri icin `git ls-tree -r --name-only <ref>` ciktisinda ara. Yoksa: **YENI dosya olarak isaretlenmis mi** (brief'te "YENI dosya" ibaresi ya da allowlist `unfrozen` icinde) kontrol et. Ikisi de degilse BULGU.
*Dogdugu olay:* 2026-11-25, D-178 ve D-181 brief'leri diske yazildi, depoya girmedi; BUILDER iki kez durdu.

**K2 — `yol:satir` referansi cozuluyor mu**
`<yol>:<sayi>` kalibindaki her referans icin: dosya var mi, o satir mevcut mu. Dosya `--dal` ref'inden `git show <ref>:<yol>` ile okunur. Cozulmezse BULGU.
*Dogdugu olay:* D-177 O-3 — kanitlar iddiayi hedef satirda gostermiyordu.

**K3 — Yer tutucu taramasi**
Kod blogu (``` ile cevrili) icindeki satirlarda `<...>` kalibi ara. **Istisna:** kabuk yonlendirmesi (`>`, `>>`, `2>&1`), HTML/XML etiketi, ve `<=` `>=` karsilastirmalari. Kalan her `<ad>` BULGU.
*Dogdugu olay:* `<PR_NO>`, `<bulunan_klasor>`, `<config_dosyasi>` kullaniciya oldugu gibi yapistirildi ve calismadi.

**K4 — Faz A taban blogu**
Brief'te su uc oge var mi: `git fetch`, `git pull --ff-only` VEYA `git merge origin/master`, ve `git merge-base --is-ancestor`. Eksik olan varsa BULGU.
*Dogdugu olay:* D-174 dali D-173 oncesinden kesildi; merge edilseydi D-173'un tamami geri alinacakti.

**K5 — Donmus dosya baglasim taramasi**
Allowlist `frozen` listesindeki her dosya icin: brief'te o dosyanin **repo genelinde** tarandigina dair bir beyan var mi (brief metninde dosya adi + "tarandi"/"olculdu"/"baglasim" gecen bir satir). Yoksa UYARI (BULGU degil) — insan karari gerektirir.
*Dogdugu olay:* D-175 A-3 — `review_precheck.py` donduruldu, fikstur baglasimi `superagent/` taranmadigi icin kacirildi, CI yapisal kirmizi oldu.

**K6 — Allowlist ↔ brief tutarliligi**
`<brief_dizini>/D-NNN_allowlist.json` varsa: (a) JSON gecerli mi, (b) `decision` alani brief adindaki D-NNN ile ayni mi, (c) `limits` anahtarlarinin tamami `unfrozen` icinde mi, (d) bir yol hem `frozen` hem `unfrozen` icinde mi. Her ihlal BULGU. Allowlist yoksa UYARI.

---

## 3. Cikti ve cikis kodlari

Satir basina tek bulgu, makine-okunur:
```
<KOD> <yol ya da metin parcasi> :: <tek cumlelik aciklama>
```
Sonda ozet: `BULGU=<n> UYARI=<n>`

| Cikis | Anlam |
|---:|---|
| 0 | BULGU yok (UYARI olabilir) |
| 1 | En az bir BULGU |
| 2 | Kullanim hatasi (dosya yok, argumansiz cagri, gecersiz ref) |

`--self-test` modu: en az **20** test, `S1..Sn` adlandirmasiyla, gecici dizinde kurulan sahte brief'ler uzerinde. Her kontrolun hem **yakaladigi** hem **yanlis alarm vermedigi** durum test edilir.

---

## 4. TRAP listesi

- **TRAP-A** — `scripts/**` DEGISMEZ. `ci_regression.txt`'e ekleme YOK (bilincli; gap beyan edilir).
- **TRAP-B** — SALT-OKUR. Hicbir dosya yazilmaz, degistirilmez.
- **TRAP-C** — `ci_gate.py` kontrol mantigi tekrarlanmaz (D-167 dersi).
- **TRAP-D** — Ag erisimi, `os.environ`, `pip install` YOK. Stdlib + git okuma komutlari.
- **TRAP-E** — Arac brief'i **onaylamaz**. Cikis 0 "brief dogru" demek degildir; ciktida bu cumle bulunmalidir.
- **TRAP-F** — Puan verilmez.
- **TRAP-G** — Yanlis alarm, kacirilan bulgudan **daha pahalidir**: K3 ve K5'te suphede kalirsan UYARI ver, BULGU verme.
- **TRAP-H** — `office_events.jsonl` staged edilmez.

---

## 5. Kabul kriterleri

1. `tools/brief_precheck.py` var, 280 satirin altinda; olculen sayi raporda.
2. `--self-test` >=20 test, hepsi gecer; komut + cikis kodu raporda.
3. Alti kontrol de (K1..K6) uygulanmis; her biri icin **yakalama** ve **yanlis alarm vermeme** testi var.
4. Cikis kodlari 0/1/2 sozlesmeye uygun; ucu de test edilmis.
5. Arac **gercek bir brief uzerinde** kosulmus: `superagent/03_briefs/D-178_BRIEF.md`. Cikti raporda aynen.
6. Ayni arac `superagent/03_briefs/D-175_BRIEF.md` uzerinde de kosulmus (gecmis brief, regresyon duygusu icin). Cikti raporda.
7. `git diff --name-only origin/master...HEAD` yalniz izinli yollari gosteriyor; `scripts/` **yok**.
8. `[CAPABILITY_GAP: brief_precheck_ci_disi]` raporda beyan edilmis.
9. Model kimligi raporda.

---

## 6. Durma kosullari

- `scripts/**` altinda bir dosyaya dokunmak gerekiyor
- Limit asilacak
- Model kimligi degisti
- Bir kontrol stdlib + git okumasiyla uygulanamiyor
- Brief ile depo celisiyor

Durmak basarisizlik degildir. **2026-11-25 gecesi BUILDER uc kez durdu ve ucunde de hakliydi.**

---

## 7. Beyan

Bu araci ARCHITECT, kendi hatalarini yakalamak icin istiyor. Bugun dokuz olcumsuz iddia yazdi; dokuzunun da yakalayicisi disaridaydi, **yazdigi anda kendisi sifir tanesini yakaladi**. Hata orani sifira inmez; hedef, hicbir hatanin merge'e kadar yasamamasidir. Bu arac o zinciri simetrik yapar: Faz B'nin bes araci var, Faz A'nin bir tane olur.

---

## 8. FAZ A-2 ERRATA — 2026-11-26 (ARCHITECT)

**Kusur:** §1 `scripts/**`'i tamamen dondurdu. Bu **yapisal olarak imkansiz** bir brief uretti: `ci_gate.py`, kod ureten her karar icin `scripts/office_verifier_dNNN.ps1` ister; yoksa PR'i docs-only sayar ve `tools/brief_precheck.py` yuzunden reddeder. Yani brief'in istedigi sey, brief'in yasakladigi sey olmadan teslim edilemezdi.

**BUILDER bunu push ONCESI yakaladi ve DURDU.** Dogru davranis; kodu yazip kapiyi kirmizi birakmadi.

**Ayni hata D-180'de de yapildi** (verifier uretilmedi, gate FAIL). 2026-11-25 aksami errata kalemi olarak not edildi, ertesi gun ayni brief kusuru tekrarlandi. ARCHITECT'in on birinci olcumsuz kusuru.

### Errata ile degisen

1. `scripts/office_verifier_d182.ps1` **acildi** (limit 115). `office_verifier_d139.ps1` sablonunun `D-139 -> D-182` ikamesiyle uretilir, **bayt-esit** olmali (`verifier_copy_check.py` PASS). Sablon disinda tek karakter degisiklik yok.
2. `scripts/` altindaki **diger her dosya donmustur** ve allowlist'te tek tek listelenmistir.
3. `scripts/ci_regression.txt`'e ekleme **HALA YAPILMAZ**; `[CAPABILITY_GAP: brief_precheck_ci_disi]` beyan edilir.

### Degisen sonuc

Bu PR artik **korunan yola dokunuyor** -> guvenlik-kritik -> reviewer **YALNIZ `claude` ya da `human`**. `devin-separate-session` KABUL EDILMEZ.

Ilk tasarim hedefi ("korunan yola dokunma, boylece ayri oturum inceleyebilsin") **basarisiz oldu ve iptal edilmistir**. Hedef zaten islemiyordu: verifier olmadan PR merge edilemezdi, yani tasarruf gercek degildi.

### Kabul kriterlerine eklenen

10. `scripts/office_verifier_d182.ps1` var, `office_verifier_d139.ps1` sablonunun D-182 ikamesiyle **bayt-esit**; `python3 scripts/verifier_copy_check.py` exit 0, cikti raporda.
11. `git diff --name-only origin/master...HEAD` ciktisinda `scripts/` altinda **yalniz** `office_verifier_d182.ps1` var; baska scripts dosyasi YOK.
