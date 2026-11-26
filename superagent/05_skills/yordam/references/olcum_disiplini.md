# OLCUM DISIPLINI (R1–R8) — D-178

Asagidaki sekiz kural gercek hatalardan turetildi. Her kural: **kural + neden + somut kontrol**.
Metin ARCHITECT ciktisidir (D-178 brief §2); yeniden yazilmadi, yapilandirildi.

## R1 — Olcmeden iddia yazilmaz

**Kural:** Her olgusal cumle ya `komut + cikis kodu` ya `dosya:satir` ile kanitlanir. Kanit yoksa cumle yazilmaz; gerekliyse `[KANIT_YOK]` ile isaretlenir.

**Neden / dogdugu olay:** D-173 brief'i "office3d korunan listede degil" dedi; `ci_protected_paths.txt:14` tam tersini soyluyordu. Builder yakaladi.

**Somut kontrol:** Rapordaki her olgusal cumle icin yaninda komut+cikis kodu ya da dosya:satir var mi diye tara; yoksa cumleyi yazma ya da `[KANIT_YOK]` koy.

## R2 — "Olctum" sozu kapsamsiz kullanilmaz

**Kural:** Olcum beyani her zaman **ne tarandi ve ne taranmadi** ile birlikte yazilir. "Bagalasim yuzeyi olculdu" yeterli degil; "`scripts/ tools/ .github/` tarandi, `superagent/` taranmadi" gerekir.

**Neden / dogdugu olay:** D-175 A-2. `superagent/` hic taranmamisti; `REVIEW_BRIEF_TEMPLATE.md:42` semayi gomuyordu. Builder DURDU. **Olcmedigini olctum demek, hic olcmemekten kotudur** — cunku karsi taraf dogrulamayi birakir.

**Somut kontrol:** "olctum" yazmadan once tarama komutunun kokten mi alt kumeden mi kostugunu yaz; taranmayan kume varsa adini beyan et.

## R3 — Bos kume uzerinde gecen kontrol GECMEZ

**Kural:** Her tarama once girdi sayisini dogrular ve sayiyi rapora yazar. Sifir girdi = kontrol kosulmadi.

**Neden / dogdugu olay:** Cikartilmis ZIP silindikten sonra kosulan kelime sayimi sifir dondu ve "temiz" diye okundu. Ayni sinif: iki dalda bayt-ozdes dosya karsilastirmasinin bosuna gecmesi.

**Somut kontrol:** Kontrolun ilk satiri girdi adedini olcsun (`n=$(... | wc -l)`); `n=0` ise kontrol FAIL sayilir, sonuc rapora sayisiyla yazilir.

## R4 — Pipeline'da `$?` son komutu olcer

**Kural:** Cikis kodu olculecekse komut tek basina kosulur: `cmd > /tmp/f; echo $?`. `cmd | tail` sonrasi `$?` `tail`'in kodudur.

**Neden / dogdugu olay:** (brief'te olay verilmedi)

**Somut kontrol:** Cikis kodu raporlanmadan once komutun pipe'siz tek basina kostugunu dogrula; pipe gerekiyorsa kod once degiskene alinir, sonra pipe kosulur.

## R5 — Dal her zaman guncel tabandan kesilir

**Kural:** Faz A'nin ILK blogu daima:

```
git fetch origin
git checkout master && git pull --ff-only
git checkout -b d-NNN-<ad>
git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK
```

**Neden / dogdugu olay:** D-174 dali D-173 oncesi bir commit'ten kesildi. Merge edilseydi **D-173'un tamami geri alinacakti**. Builder'in kendisi degil, ucuncu bir taraf yakaladi.

**Somut kontrol:** Dal acildiktan sonra `git merge-base --is-ancestor origin/master HEAD && echo TABAN_OK` ciktisi `TABAN_OK` olmadan hicbir dosyaya dokunma.

## R6 — Yer tutuculu komut verilmez

**Kural:** `<PR_NO>`, `<klasor>`, `<dosya>` iceren hicbir komut teslim edilmez. Her komut kopyalanip oldugu gibi kosulabilmelidir. Numara bilinmiyorsa argumansiz calisan bicim kullanilir (`gh pr checks --watch`).

**Neden / dogdugu olay:** (brief'te olay verilmedi)

**Somut kontrol:** Teslimden once rapordaki/brief'teki her komut blogunda `<` veya `>` ara; varsa komut teslim edilmez, numara olculup gercek deger yazilir.

## R7 — Donmus dosyanin baglasim yuzeyi REPO GENELINDE olculur

**Kural:** Bir dosya donduruluyorsa, onun semasina/fikstrune bagli her yer taranir — alt kumede degil, kokten.

**Neden / dogdugu olay:** D-175'te `review_precheck.py` donduruldu, fikstur bir review kaydi uretiyordu, CI yapisal kirmizi oldu.

**Somut kontrol:** `grep -rln "<sema imzasi>" --exclude-dir=.git .` kokten kosulur; alt kume listesiyle yetinilmez, kok dizindeki sozlesme dosyalari da (or. `AGENTS.md`) kapsanir. Sonuc listesi ve sayisi brief'e yazilir.

## R8 — Goreli yol .NET API'sine verilmez

**Kural:** `[IO.File]::ReadAllText("x.md")` .NET'in CWD'sini kullanir, PowerShell'inkini degil. Tam yol verilir ya da `Get-Content` kullanilir.

**Neden / dogdugu olay:** (brief'te olay verilmedi)

**Somut kontrol:** PowerShell dosyasinda `[IO.File]::` ve `[System.IO.` kalibi taranir; goreli yol alan cagri varsa FAIL sayilir, tam yol ya da `Get-Content` ile degistirilir.
