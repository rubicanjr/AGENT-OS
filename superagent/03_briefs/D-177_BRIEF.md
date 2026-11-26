# D-177 BRIEF — D1-D13 KANIT MATRISI (puan YOK, yalniz kanit indeksi)

- **Karar:** D-177
- **ARCHITECT:** claude · **BUILDER:** `devin` (SWE-2.1) · **VERIFIER:** ayri Devin oturumu / claude / human · **COMMITTER:** kullanici
- **Dal:** `d-177-kanit-matrisi` · **Base:** `master @ 9f0ceee9b636076ff2f96c3e6abac38942d353b9`
- **Tarih:** 2026-11-25

---

## 1. NEDEN

Kullanicinin elindeki rapor (*"Agent OS Sistemlerinin Kanita Dayali ve Adversarial Karsilastirmasi"*, 23 Kasim 2026)
Agent OS sistemlerini **D1-D13** boyutlarinda, agirlikli bir rubrikle puanliyor. Rubrigin kanit cipalari:

| Puan | Kanit |
|---|---|
| 3 | Dokumante + gosterilebilir davranis |
| 4 | **Dogrulanabilir artefakt**: kod, schema, test, CI, changelog |
| 5 | **Bagimsiz yeniden uretim** veya production kaniti |
| N/A | Yeterli kanit yok; puan sayilmaz, agirlik yeniden normalize EDILMEZ |

Esik: agirlikli skor >= 3,70 · kanit kapsami >= 0,90 · D4 >= 2 · D5 >= 2.

**Bu karar AGENT OS'u PUANLAMAZ.** Sebep rubrigin kendisinde: 5 tanim geregi disaridan gelir
(bagimsiz yeniden uretim), ve kendi sistemini puanlayan taraf bu rubrikte guvenilir degildir. Raporun
yanlilik tablosu bunu acikca yaziyor: *"Vendor benchmark bagimsiz kanit sayilmiyor."*

Yapilacak olan sey farkli ve daha degerli: **ucuncu bir tarafin puanlayabilecegi kanit indeksini uretmek.**
Boylece puani biz degil, disarisi verir — ve puan degistiginde nedenini `yol:satir` duzeyinde gorebiliriz.

## 2. CIKTI: `superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md`

Her boyut icin bir bolum. Bolum sablonu **birebir** su:

```
## D<N> <ad> (agirlik 0,XX)

**Rubrik tanimi:** <raporun tanimindan tek cumle>

**Kanit:**
- `<yol>:<satir>` — <o satirin NE gosterdigi, tek cumle>
- `komut: <kosulabilir komut>` — <beklenen cikti ozeti>
- `test: <test adi>` — <nerede tanimli: yol:satir>
- `ci: <run id ya da job adi>` — <ne gosteriyor>

**YOK:**
- <rubrigin istedigi ama repoda bulunmayan artefakt, tek cumle>
```

Kurallar:

1. **PUAN YAZILMAZ.** Ne sayi, ne "guclu/zayif", ne "bence 4 eder". (TRAP-A)
2. Her kanit satiri **dogrulanabilir** olmali: `yol:satir`, kosulabilir komut, test adi ya da CI run id.
   Dogrulanamayan hicbir cumle girmez. (TRAP-D)
3. Bulunamayan artefakt **`YOK`** altinda, acikca yazilir. Bos birakmak ya da atlamak YASAK —
   eksik kanit rubrikte N/A'ya doner ve N/A sessizce iyi puana donusmemelidir.
4. "muhtemelen", "buyuk olasilikla", "benzer bir sey var" gibi ifadeler YASAK. Ya kanit var ya YOK.
5. 13 boyutun **hepsi** bolum olarak bulunacak; bos bolum olmayacak.

Boyutlar ve agirliklar (rapordan, degistirilmeden):
D1 Mimari/orkestrasyon 0,10 · D2 Bellek/baglam 0,07 · D3 Tool/skill 0,08 · D4 Guvenilirlik 0,13 ·
D5 Guvenlik/izolasyon 0,13 · D6 Gozlemlenebilirlik 0,09 · D7 Eval/QA 0,08 · D8 Human control 0,07 ·
D9 Maliyet/perf 0,06 · D10 Tasinabilirlik 0,06 · D11 DX/operasyon 0,05 · D12 Yonetisim/uyum 0,04 ·
D13 Ekosistem/dayaniklilik 0,04

## 3. CIKTI: `tools/kanit_dogrula.py`

Matrisin kendisini dogrulayan stdlib arac. **SALT-OKUR**, dosyaya yazmaz.

Yapmasi gerekenler:

1. Matrisi ayristir; 13 bolumun hepsi var mi, basliklar ve agirliklar beklenenle ayni mi.
2. Her `` `<yol>:<satir>` `` referansi icin: dosya var mi, o satir numarasi dosyada mevcut mu.
   Cozulmeyen referansi `id` ile raporlar.
3. Her `komut:` satirinin bicimsel gecerliligi (bos degil, tek satir, <=300 karakter).
4. **Puan sizintisi taramasi:** matris govdesinde `0-5` arasi bir puan iddiasi ya da
   "puan", "skor", "score" kelimesiyle sayi eslesmesi varsa IHLAL olarak raporlar (TRAP-A kilidi).
5. Her boyutta en az bir `Kanit:` ya da en az bir `YOK:` maddesi var mi.
6. `--self-test` modu **ZORUNLU**: yukaridakilerin her biri icin pozitif + negatif gecici fikstur testi.

**Cikis kodlari:** `0` matris tutarli · `1` referans/bicim/puan-sizintisi ihlali · `2` girdi/ortam hatasi.

**Yasaklar:** ag erisimi, `subprocess`, `os.environ`, API anahtari okuma. Kaynak taramasiyla kendi testinde kilitlenecek.

## 4. TRAP listesi

- **TRAP-D177-A** — **PUAN VERME.** Matriste hicbir boyuta sayi, derece ya da nitel puan yazilmaz.
  `kanit_dogrula.py` bunu kendi testiyle kilitler. Puan verme ihtiyaci duyarsan **DUR ve sor**.
- **TRAP-D177-B** — **KORUNAN YOLA DOKUNMA.** Bu kararin guvenlik-kritik OLMAMASI bir tasarim hedefidir:
  `superagent/04_docs_memory_context/**` ve `tools/**` korunan listede degil; yeni verifier sablonla
  bayt-esit oldugu icin muaf (`ci_gate.py` satir 406-409); `DECISION_LOG` append oldugu icin muaf.
  `scripts/**`, `superagent/05_skills/**`, `superagent/00_charter/**` (append haric), `AGENTS.md`
  degisirse karar guvenlik-kritige doner ve reviewer yalniz `claude`/`human` olabilir. **DUR ve sor.**
- **TRAP-D177-C** — `scripts/ci_regression.txt`'e **EKLEME**. `kanit_dogrula`'nin regresyon listesine
  girmesi dogru bir hedeftir ama o dosya korunan yoldur; TRAP-B'yi bozar. Sonraki karara birakildi,
  rapora gap olarak yazilir.
- **TRAP-D177-D** — **KANITSIZ CUMLE YAZMA.** Her satir `yol:satir`, komut, test adi ya da CI run id
  tasiyacak. Bu kararin tamami bu kurali uygulamak icin vardir; ihlali kararin kendisini gecersiz kilar.

## 5. LIMITLER

| Yol | Limit |
|---|---|
| `superagent/04_docs_memory_context/D1-D13_KANIT_MATRISI.md` | 400 |
| `tools/kanit_dogrula.py` | 250 |
| `scripts/office_verifier_d177.ps1` | 115 (ARCHITECT uretti, DEGISMEZ) |

INC-06: teslimde olc, **pay birak**. Asim -> DUR.

## 6. CIKTI ve DURMA KOSULLARI

- Dal: `d-177-kanit-matrisi` · PR `master`'a; merge **kullanicinin**
- Rapor (`D-177_REPORT.md`): yollar + satir + SHA256, matris kapsami (kac boyut / kac kanit satiri /
  kac YOK), TRAP-A..D raporu, **kullanilan model kimligi ve surumu**, gaps
- QA (`qa_reports/D-177.json`): 8 kriter, puan yalniz 5/3/0

### Bu kararin ozel hedefi

Bu karar **korunan yola dokunmadigi icin** `ci_gate` bagimsiz review'u zorunlu kilmaz; kayit verilirse
`critical=False` ile dogrulanir ve reviewer **`devin-separate-session`** olabilir
(`ci_gate.py` satir 414-415). Yani bu karar **ARCHITECT/VERIFIER olarak claude olmadan kapatilabilir.**
Bu bilerek secildi: 2026-11-29 sonrasi akisin canli provasidir. Review'u **ayri bir Devin oturumu**
yapmali; builder oturumu kendi isini inceleyemez (`reviewer != builder`).

### Durma kosullari

- Puan verme ihtiyaci dogarsa **DUR** (TRAP-A)
- Donmus/korunan bir yol degismesi gerekirse **DUR** (TRAP-B) — kararin bensiz kapanabilmesini bozar
- `ci_regression.txt` degismesi gerekirse **DUR** (TRAP-C)
- Bir boyut icin ne kanit ne de YOK yazilamiyorsa **DUR ve olcumu getir**
- `bash scripts/ci_verify.sh` ciktisi base'e gore **degisirse DUR** (bu karar hicbir mevcut testi etkilememeli)
- Limit asilirsa **DUR**
- **Oturum sirasinda model degisirse DUR**, degisimi bildir, devam etme

### BUILDER'a not

Bu matris, bugun (2026-11-25) kapanan D-173 ve D-174 ile su an acik olan D-175'in artefaktlarini da
kapsamalidir: `ci_gate.py --self-test` 68/68, `ci_regression.txt` 17 modul, `yerel_kapi.py` hook'u,
`approvals.py` + `role_gate.py`, `office_events.jsonl` append-only akisi, `eval_task_runner.py`
(`measurement_status = NOT_RUN`), `verifier_copy_check` sablon zinciri. Bunlar **kanit**, iddia degil —
her birini `yol:satir` ya da kosulabilir komutla baglayacaksin.
