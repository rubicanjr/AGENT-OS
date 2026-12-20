# REVIEW BRIEF TEMPLATE — bagimsiz guvenlik review'u (D-139, sabit sablon)

Bu sablon DEGISTIRILMEDEN kullanilir; BUILDER yalniz `<...>` alanlarini doldurur. Sablonu degistiren PR korunan yola dokunur (kendisi review ister).
Review'u BUILDER'in baglamini GORMEYEN ayri bir reviewer yapar (`reviewer`: `claude` | `deepseek` | `human` | `devin-separate-session`; korunan yola dokunan PR'da yalniz `claude`, `deepseek` ya da `human`). Reviewer kod YAZMAZ, commit/push/PR yorumu YAPMAZ, paket kurmaz, `.env`/token okumaz.

## Reviewer'a verilecek metin

```
Repo: rubicanjr/AGENT-OS. PR: <PR URL>. Incelenecek commit (tam SHA): <reviewed_sha>. Base: <base ref>.
Rolun: BAGIMSIZ GUVENLIK REVIEWER. Salt okunur calis: kod degistirme, commit/push/PR yorumu YOK, paket kurulumu YOK,
.env/token/pano okuma YOK. PR aciklamasina ve BUILDER'in raporlarina GUVENME; iddialari dosya:satir ile kendin olc.
Once AGENTS.md, superagent/00_charter/ROLE_SEPARATION.md ve bu PR'in D-NNN_BRIEF.md + D-NNN_allowlist.json dosyalarini oku.
Kapsam: `git diff <base>...<reviewed_sha>` icindeki HER dosya. Ozellikle bak:
  1) kapi atlatma: CI/verifier/karar kapisi olcmeden yesil verebilir mi (fail-open, SKIP, eksik dosya, hata yutma)?
  2) kapinin girdilerini PR'in kendisi mi yaziyor (workflow, allowlist, test listesi, korunan yol listesi)?
  3) donmus dosyalar: rename/silme/harf farki/runtime dosyasi ile gorunmeden degisebilir mi?
  4) kullanici makinesinde kosan kod: token, subprocess, path, CORS, egress, otomatik guncelleme.
  5) kayit butunlugu: verify/review kaydi, DECISION_LOG, journal sahte/yeniden yazilmis olabilir mi?
  6) workflow: izinler, secret, tetikleyici, enjeksiyon, tedarik zinciri (action pin'leri).
  7) beyan edilen capability gap'ler dogru ve eksiksiz mi; telafileri gercek mi?
Cikti (Turkce, "Gercek Durum (kanita bagli)" ile baslar):
  A) Tehdit listesi tablosu (tehdit, yuzey dosya:satir, mevcut onlem, kalan risk).
  B) Bulgular: ID (Y-n / O-n / D-n), siddet (YUKSEK / ORTA / DUSUK), dosya:satir, senaryo, onerilen duzeltme.
     Calistirmadan cikardigin davranisi `UNVERIFIED (kosulmadi)` diye isaretle.
  C) Sonuc: YUKSEK / ORTA / DUSUK sayilari, incelenen tam SHA, merge tavsiyesi.
Raporu `D-NNN_INDEPENDENT_REVIEW.md` adli ek olarak ver. YUKSEK = kapinin atlanmasi, yetki yukseltme, gizli deger sizmasi,
kullanici makinesinde istenmeyen kod calismasi ya da kayit sahteciligi; emin degilsen ust siddeti sec.
```

## Delta review (ayni reviewer oturumuna)

```
Delta review: onceki inceledigin commit <onceki_sha>, yeni commit <yeni_sha>. `git diff <onceki_sha>..<yeni_sha>` icindeki her
degisikligi incele; onceki her bulgunun KAPANDI / KISMEN / ACIK durumunu dosya:satir ile yaz; yeni bulgulari ayni bicimde ekle.
Ayni cikti bicimi; rapor adi `D-NNN_INDEPENDENT_REVIEW.md` (tam rapor, delta bolumu sonda).
```

## Raporun repoya girisi (kayit inceleyicinin bayt degismemis ciktisidir; kullanici ya da D-220 geregi operator yetkisiyle BUILDER commit eder)

1. Rapor eki BAYT DEGISMEDEN `superagent/03_briefs/D-NNN_INDEPENDENT_REVIEW.md` olarak eklenir (ozetleme/filtreleme YOK).
2. `superagent/04_docs_memory_context/qa_reports/D-NNN-review.json`:
   `{"decision_id":"D-NNN","reviewed_sha":"<40 hane>","yuksek":0,"orta":0,"dusuk":0,"reviewer":"claude","builder":"devin","session_url":"https://claude.ai/code/session_<id>","report_sha256":"<raporun SHA256'si>","builder_model":"<builder model kimligi ve surumu, or. devin/swe-2.1>","reviewer_model":"<reviewer model kimligi ve surumu, or. claude-opus-5>","kanit":[{"komut":"<kosulan komut>","exit":0},{"komut":"...","exit":0},{"komut":"...","exit":1}]}`
   `reviewer`: `claude` (session_url `https://claude.ai/code/session_<id>`) | `deepseek` (D-218; session_url bos ya da https) | `human` (session_url bos olabilir) | `devin-separate-session` (`https://app.devin.ai/sessions/<32 hex>`; korunan yola dokunan PR'da GECERSIZ). `builder`: isi yazan kimlik (kucuk harf). `report_sha256` her turde zorunlu. `builder_model`/`reviewer_model`: bos olmayan, <=120 karakter; ikisi de raporda metin olarak gecmeli. `kanit`: en az 3 kayit; `komut` bos olmayan string <=300, `exit` int (bool degil); her komut raporda metin olarak gecmeli.
3. `scripts/ci_gate.py` olcer: `reviewer` gecerli ve `reviewer != builder`, korunan yolda reviewer `claude`/`deepseek`/`human`, `session_url` reviewer turunun deseninde, `yuksek=0`, rapor ozeti esit, `reviewed_sha` head'in atasi, sonrasinda yalniz kapanis yollari degismis.
4. YUKSEK bulgu varsa kayit `yuksek>0` ile yazilir (CI kirmizi kalir) ya da hic yazilmaz; duzeltmeden sonra DELTA review istenir.
