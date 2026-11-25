# D-178 BRIEF — YORDAM SKILL'LERI

**Karar:** D-178 · **Faz A yazari:** ARCHITECT (claude-opus-5) · **Tarih:** 2026-11-25
**BUILDER:** devin/swe-2.1 · **Reviewer sarti:** `superagent/05_skills/**` KORUNAN YOL → reviewer yalniz `claude` veya `human` (D-139 C-2).

---

## 0. Neden

ARCHITECT'in surec bilgisi su an yalniz konusmalarda duruyor. Bu karar onu makine-okunur, tekrarlanabilir skill'lere cevirir. Gerekce acik: **2026-11-28'den sonra ARCHITECT erisimi yok.** Bu brief'teki kurallarin tamami gercek hatalardan tureтilmistir; her kuralin altinda hangi olayda dogdugu yazilidir.

**Bu karar yeni yetenek eklemez.** Var olan disiplini dosyaya yazar.

---

## 1. Kapsam

### Uretilecek dosyalar

| Yol | Limit | Icerik |
|---|---:|---|
| `superagent/05_skills/yordam/SKILL.md` | 120 | Giris + ne zaman hangi reference okunur |
| `superagent/05_skills/yordam/references/olcum_disiplini.md` | 180 | R1–R8 kurallari |
| `superagent/05_skills/yordam/references/faz_runbook.md` | 200 | Faz A / B / C adim adim |
| `superagent/05_skills/yordam/references/review_yordami.md` | 220 | Inceleme yordami + K1–K4 + mutasyon |
| `superagent/05_skills/yordam/references/harness_denetimi.md` | 150 | Builder harness'i devreye almadan once |

Limitler **tavan**, hedef degil. INC-06: pay birak, teslimde olc.

### Kapsam DISI
- Mevcut hicbir skill dosyasi degistirilmez.
- `scripts/**`, `tools/**`, `AGENTS.md`, `ci_regression.txt` DEGISTIRILMEZ.
- `SKILL_REGISTRY.md` guncellemesi bu karara DAHIL DEGIL (ayri karar).

---

## 2. `olcum_disiplini.md` — icerik (ARCHITECT metni, aynen kullan)

Asagidaki sekiz kural gercek hatalardan turetildi. Her birini **kural + neden + somut kontrol** olarak yaz.

**R1 — Olcmeden iddia yazilmaz.**
Her olgusal cumle ya `komut + cikis kodu` ya `dosya:satir` ile kanitlanir. Kanit yoksa cumle yazilmaz; gerekliyse `[KANIT_YOK]` ile isaretlenir.
*Dogdugu olay:* D-173 brief'i "office3d korunan listede degil" dedi; `ci_protected_paths.txt:14` tam tersini soyluyordu. Builder yakaladi.

**R2 — "Olctum" sozu kapsamsiz kullanilmaz.**
Olcum beyani her zaman **ne tarandi ve ne taranmadi** ile birlikte yazilir. "Bagalasim yuzeyi olculdu" yeterli degil; "`scripts/ tools/ .github/` tarandi, `superagent/` taranmadi" gerekir.
*Dogdugu olay:* D-175 A-2. `superagent/` hic taranmamisti; `REVIEW_BRIEF_TEMPLATE.md:42` semayi gomuyordu. Builder DURDU. **Olcmedigini olctum demek, hic olcmemekten kotudur** — cunku karsi taraf dogrulamayi birakir.

**R3 — Bos kume uzerinde gecen kontrol GECMEZ.**
Her tarama once girdi sayisini dogrular ve sayiyi rapora yazar. Sifir girdi = kontrol kosulmadi.
*Dogdugu olay:* Cikartilmis ZIP silindikten sonra kosulan kelime sayimi sifir dondu ve "temiz" diye okundu. Ayni sinif: iki dalda bayt-ozdes dosya karsilastirmasinin bosuna gecmesi.

**R4 — Pipeline'da `$?` son komutu olcer.**
Cikis kodu olculecekse komut tek basina kosulur: `cmd > /tmp/f; echo $?`. `cmd | tail` sonrasi `$?` `tail`'in kodudur.

**R5 — Dal her zaman guncel tabandan kesilir.**
Faz A'nin ILK blogu daima:
```
git fetch origin
git checkout master && git pull --ff-only
git checkout -b d-NNN-<ad>
git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK
```
*Dogdugu olay:* D-174 dali D-173 oncesi bir commit'ten kesildi. Merge edilseydi **D-173'un tamami geri alinacakti**. Builder'in kendisi degil, ucuncu bir taraf yakaladi.

**R6 — Yer tutuculu komut verilmez.**
`<PR_NO>`, `<klasor>`, `<dosya>` iceren hicbir komut teslim edilmez. Her komut kopyalanip oldugu gibi kosulabilmelidir. Numara bilinmiyorsa argumansiz calisan bicim kullanilir (`gh pr checks --watch`).

**R7 — Donmus dosyanin baglasim yuzeyi REPO GENELINDE olculur.**
Bir dosya donduruluyorsa, onun semasina/fikstrune bagli her yer taranir — alt kumede degil, kokten.
*Dogdugu olay:* D-175'te `review_precheck.py` donduruldu, fikstur bir review kaydi uretiyordu, CI yapisal kirmizi oldu.

**R8 — Goreli yol .NET API'sine verilmez.**
`[IO.File]::ReadAllText("x.md")` .NET'in CWD'sini kullanir, PowerShell'inkini degil. Tam yol verilir ya da `Get-Content` kullanilir.

---

## 3. `faz_runbook.md` — icerik

### Faz A (ARCHITECT)
1. Guncel taban (R5 blogu, aynen).
2. Kapsam yaz: uretilecek dosyalar, limitler, kapsam disi.
3. Donmus dosyalar icin R7 taramasi yap ve **sonucu brief'e yaz**.
4. TRAP listesi yaz.
5. Durma kosullari yaz (asagida).
6. Allowlist uret.

### Faz B (BUILDER)
1. `git branch --show-current` ile dali dogrula.
2. Brief'i oku. Kapsam disi hicbir dosyaya dokunma.
3. Brief yanlis ya da eksikse **DUR ve sor**. Tahmin etme, genisletme.
4. Her iddiayi komut + cikis koduyla raporla.
5. Model kimligini rapora yaz. Oturum icinde model degisirse **DUR**.
6. Push et, PR ac. **DECISION_LOG'a dokunma** — o Faz C.

### Faz C (COMMITTER = insan)
1. CI yesil mi.
2. Bagimsiz review kaydi var mi, `reviewed_sha` HEAD'e esit mi.
3. DECISION_LOG satirini yaz.
4. Merge. **Merge yalniz insanda** (D-139 C-1).

### Durma kosullari (BUILDER icin, tamami)
- Brief ile depo celisiyor
- Kapsam disi bir dosyaya dokunmak gerekiyor
- Limit asilacak
- Model kimligi degisti
- Donmus dosya degismeden test gecmiyor
- Korunan yola dokunmak gerekiyor

Durmak basarisizlik degildir. **Bu projede builder'in durdugu her sefer brief yanlisti.**

---

## 4. `review_yordami.md` — icerik

### Girdi
`reviewed_sha` daima **dalin anlik HEAD'inden** alinir (`git rev-parse HEAD`), brief'ten ya da hafizadan degil.

### Kayit semasi (D-175 K1–K4, zorunlu)
`builder_model`, `reviewer_model` (string, bos degil, <=120 karakter), her ikisi de raporda metin olarak gecer; `kanit` >=3 kayit, her biri `{komut: <=300 string, exit: int ve bool DEGIL}`; her komut raporda metin olarak gecer.

**Bilinen bosluk:** K4 komut metnini arar, **cikis kodunu aramaz**. K5 onerisi acik backlog kalemidir.

### Mutasyon rutini (zorunlu)
En az **bes** bagimsiz mutasyon. Her biri icin:
1. Mutasyonu uygula
2. Testin **KIRMIZI** oldugunu gor ve cikis kodunu yaz
3. Geri al
4. Testin **YESIL** oldugunu gor ve cikis kodunu yaz

Yakalanmayan mutasyon **acik bulgudur**, dipnot degil. Rapora "MUT-n yakalanmadi" diye yazilir ve bir sonraki karara tasinir.

### Bulgu seviyeleri
- **YUKSEK** — merge engeli
- **ORTA** — kapatilmali, ya bu kararda ya acikca devredilerek
- **DUSUK** — beyan yeter

**Devredilen bulgu, hedef karar acilmadan kapanmis sayilmaz.** D-160'in dort bulgusu D-157/D-166/D-169'a devredildi; ucunun de karar satiri bugune kadar yazilmadi (OF-020).

### Bagimsizlik dereceleri — oldugu gibi beyan et
| Derece | Anlami |
|---|---|
| Ayni oturum | Bagimsiz DEGIL |
| Ayri oturum, ayni model | Oturum ayrimi var, baglam ayrimi belirsiz (kalici hafiza tasiyabilir) |
| Ayri model | Heterojen dogrulama |
| Ayri taraf + ayri model | En guclu |

Review kaydinda hangisinin gecerli oldugu **yazilir**. "Bagimsiz" kelimesi derece belirtmeden kullanilmaz.

### Kalici kusur (beyan edilmeli)
Brief'i yazan taraf ile review'u yapan taraf cogu kararda ayni. D-167 O-2, D-168, D-170, D-171, D-172 — **bes tekrar**. Faz A'yi olcen yerel arac YOK. Her review raporu bu durumu §0'da beyan eder.

---

## 5. `harness_denetimi.md` — icerik

Yeni bir builder harness'i devreye almadan once, sirayla:

1. **Talimat teslimi** — AGENTS.md ajana ulasiyor mu? Ajana dosyadan tek bir satiri sor, cevabi kontrol et.
2. **Yapilandirma taramasi** — config dosyalarinda duz metin anahtar var mi (`grep -i 'key\|token\|secret'`). Sonucu bayt sayisiyla raporla.
3. **Izin katmani** — hangi araclar etkin? Yazma yetkisi hangi kapsamda?
4. **Kacis yollari** — ajanin kendi yapilandirmasini degistirebildigi araclar (plugin yoneticisi, alt ajan, workflow) kapatildi mi? **Promptla yasaklamak mekanik koruma degildir**; beyan et.
5. **Model kimligi** — hangi model, hangi efor seviyesi? Saglayici modeli oturum icinde degistirebiliyor mu?
   *Dogdugu olay:* D-174'te harness modeli **sormadan uc kez** takas etti; biri `:free` proxy idi. Atif yalniz dosya mtime'i ile takas saati karsilastirilarak kurtarildi.
6. **Gizli degerlendirme seti** — ajanin baglamina girmedigini dogrula. `hidden_manifest.json` ACILMAZ.
7. **Alt ajan mirasi** — alt ajanlar ayni izin preset'ini devraliyor mu? Olculmediyse `[CAPABILITY_GAP]` beyan et.

Her maddenin sonucu komut + cikis koduyla yazilir (R1).

---

## 6. TRAP listesi

- **TRAP-A** — Mevcut hicbir skill dosyasina dokunma. Yalniz `superagent/05_skills/yordam/` altinda yeni dosya.
- **TRAP-B** — `scripts/**`, `tools/**`, `AGENTS.md`, `ci_regression.txt` DEGISMEZ.
- **TRAP-C** — Bu brief'teki kural metinleri **ARCHITECT ciktisidir**; yeniden yazma, ozetleme, "iyilestirme". Yapilandir ve paketle.
- **TRAP-D** — Kural uydurma. Dokuz'uncu bir kural ekleme. Eksik gorursen rapora yaz, dosyaya yazma.
- **TRAP-E** — `superagent/05_skills/**` korunan yoldur; bu PR guvenlik-kritiktir, reviewer `claude` ya da `human` olmak zorundadir.

---

## 7. Kabul kriterleri

1. Bes dosya var, her biri limitin altinda; olculen satir sayilari raporda.
2. R1–R8'in sekizi de `olcum_disiplini.md`'de, her biri **kural + neden + somut kontrol** uclusuyle.
3. Her kuralin dogdugu olay yazili.
4. Faz A/B/C runbook'u ve alti durma kosulu tam.
5. Mutasyon rutini dort adimiyla (uygula / kirmizi gor / geri al / yesil gor) yazili.
6. Bagimsizlik derecesi tablosu var.
7. `SKILL.md` hangi durumda hangi reference'in okunacagini soyluyor.
8. Mevcut hicbir dosya degismedi — `git diff --name-only origin/master...HEAD` yalniz yeni bes dosyayi gosteriyor.
9. Model kimligi raporda.

---

## 8. Beyan

Bu brief'i ARCHITECT yazdi. Kod sonrasi review'u ayni taraf yaparsa bu **altinci tekrar** olur (D-167 O-2 / D-168 / D-170 / D-171 / D-172). Mumkunse reviewer `human` olsun; degilse bu durum review raporunun §0'inda beyan edilsin.
