# REVIEW.md — AGENT OS inceleme sozlesmesi

Bu dosyayi **her reviewer** okur: Devin Review botu ve bagimsiz reviewer (Claude
ya da insan). Amaci genel kodlama tavsiyesi vermek degil; bu depoda **gercekten
yasanmis** hata siniflarini her incelemede kontrol altina almaktir.

Her kural bir olaya dayanir. Kaynak: D-149, D-152, D-160, D-167, D-168
raporlari ve bagimsiz review kayitlari.

---

## 1. Kapsam — beyan etmek okumanin yerine gecmez

Diff'teki **HER** dosya okunur. "Geri kalanini okumadim" diye beyan edip onay
vermek gecersizdir.

> **Olay (D-167):** Reviewer 14 yolun 9'unu okuyup APPROVE verdi, kalan 5'i
> "okunmadi" diye beyan etti. Devin Review bunu buldu; bulgu dogruydu. Eksik
> 5 dosyada iki yeni bulgu cikti.

Kontrol: incelenen dosya sayisi = diff'teki dosya sayisi mi?

## 2. Kimlik degerleri git'ten okunur

SHA, hash, dosya boyutu, satir sayisi: **git nesnesinden ya da bir komuttan**
okunur. Ekran goruntusunden, rapordan ya da hafizadan kopyalanmaz.

> **Olay (D-149):** Reviewer `reviewed_sha`'ya `...5faf180e3e6...` yazdi,
> dogrusu `...5faf100e3e6...` idi. Tek karakter.
> **Olay (D-167):** Ekran goruntusunden okunan SHA'da bir rakam fazlaydi.

Ek tuzak: **Windows calisma agaci CRLF, git blob LF.** Diskten alinan SHA256
rapordakiyle tutmaz. Karsilastirmadan once `git show <ref>:<yol>` kullan.

## 3. Her sayi bir komuttan gelir

Rapordaki ya da review'daki hicbir sayi tahmin olamaz. Olculmediyse yazilmaz;
yazilacaksa `[ESTIMATED]` etiketlenir.

> **Olay:** Reviewer "yaklasik 120 skill" dedi; olcum 313 cikti.
> **Olay (D-168):** Raporun test listesinde `T-C4` satiri iki kez yapistirilmisti;
> reviewer listeyi okudu ve saymadigi icin gormedi.

Kontrol: raporun iddia ettigi her sayiyi **bagimsiz olarak yeniden uret.**
Sonuc tutuyorsa iddia dogrulanmistir; tutmuyorsa bulgudur.

## 4. Bir araci cagirmadan once arayuzunu oku

Aracin kendi basligindaki/yardimindaki kullanim kuralini okumadan cagirma.

> **Olay (D-168 kapanisi):** `on_kontrol.ps1` commit'ten ONCE kosuldu ve FAIL
> verdi. Aracin **2. satirinda** yaziyordu: "`git commit` SONRASI, `git push`
> ONCESI kosulur."
> **Olay (D-168 review'u):** `ci_gate.py --event local` `--branch` verilmeden
> cagrildi; kapi karar ID'sini checked-out daldan okuyup **sahte `CI_GATE PASS`**
> yazdi (`ci_gate.py:488`). Ucuncu denemede dogru sonuc alindi.

Kontrol: kapiyi ya da bir dogrulayiciyi elle cagiran her iddia icin
**hangi parametrelerle cagrildigi** yazili mi? `n=0` degisen dosya ile alinan
PASS, PASS degildir.

## 5. Ikincil etki: bu degisiklik neyi YENI kosturacak?

CI yapilandirmasina (`ci_regression.txt`, `ci_verify.*`, allowlist `tests`)
eklenen her satir icin sor: **bu, daha once kosmayan neyi kosturmaya basliyor?**

> **Olay (D-168, O-4):** Reviewer'in kendi onerisi (`approvals 31`) ubuntu
> job'una `tools/approvals.py --self-test`'i soktu; o self-test
> `test_approvals.py:131`'deki **sureye bagli** bir iddiayi CI yoluna tasidi.
> Yuklu makinede kod hatasi olmadan kirmizi verebilir. §1b'de "CI 3 denemede
> yesile donmuyor" bir DURMA KOSULU oldugu icin yanlis pozitif durus uretir.

Kontrol: yeni kosan testlerde sureye/siraya/ortama bagli iddia var mi?

---

## 6. AGENT OS'a ozel zorunlu kontroller

- **Donmus disiplini:** degisen her yol allowlist'in `unfrozen` listesinde ve `unfreeze_scope` icinde mi? `FROZEN_VIOLATIONS=0` mi?
- **Korunan yol:** `scripts/ci_protected_paths.txt` desenlerine dokunuluyorsa bagimsiz review kaydi ZORUNLU.
- **Fail-closed:** yeni eklenen her karar noktasi beyaz liste mi (yalniz bilinen iyi durum gecer), yoksa kara liste mi (bilinmeyen durum gecer)? Kara liste bulgudur.
- **LLM-as-judge yok:** deterministik kontrolun (test, derleyici, sema, izin motoru) yerine model hukmu konulamaz.
- **Journal:** `office_events.jsonl` commit edilmez, geri alinmaz; SHA256 once = sonra.
- **Limitler:** `scripts/limit_scan.py` ile olculur, tahmin edilmez; pay birakilir (INC-06).
- **Verifier kopyasi:** `office_verifier_dNNN.ps1` sablonun bayt-esit kopyasi mi (`verifier_copy_check.py`)? Elle duzenlenmis mi?
- **Rol ayrimi:** `reviewer != builder`. Brief'i yazan taraf kod sonrasi review'u da yapiyorsa **bu beyan edilmelidir** (D-167 O-2, D-168 §0).
- **Kapanis yollari:** review'dan sonra yalniz rapor/QA/review/verify/DECISION_LOG/gunluk degisebilir; baskasi DELTA REVIEW ister.

## 7. Bulgu seviyeleri

- **YUKSEK** — merge YOK. Guvenlik acigi, fail-open davranis, donmus ihlali, yanlis olcum uzerine kurulu bir iddia.
- **ORTA** — merge'i bloklamaz ama kayda gecer ve genelde ayri karar acar.
- **DUSUK** — not duser; ayri is gerektirmez.

Bulgu **olcume** dayanmali: dosya:satir, komut ciktisi, exit kodu. "Bence daha
iyi olurdu" bulgu degildir.

## 8. Gurultu azaltma — bunlari bulgu olarak yazma

- Bicim/stil tercihleri (deponun kendi deseni disinda).
- Kapsam disi oldugu brief'in REDDEDILENLER bolumunde **zaten yazili** olan seyler.
- Mevcut, bu kararda degismemis davranislar — **eger** karar onlari kotulestirmiyorsa. Kotulestiriyorsa bulgudur.
- Yeni bagimlilik onerileri: AGENTS.md §6 paket kurulumunu yasakliyor, stdlib disi oneri gecersizdir.

## 9. Reviewer kendi hatasini yazar

Review sirasinda reviewer kendi onceki hatasini ya da brief'indeki kusuru
fark ederse, **review raporunda acikca duzeltir.** Ozur degil, duzeltme ve
kalici onlem (AGENTS.md §2.8).

> Bu depoda brief/review tarafindaki hatayi iki kez BUILDER buldu (D-167, D-168).
> Bu normaldir ve beklenir; gizlenmesi degildir.
