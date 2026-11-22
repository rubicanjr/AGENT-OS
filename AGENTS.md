# AGENTS.md — AGENT OS calisma sozlesmesi

Bu dosya bu repoda calisan TUM ajanlar icindir (Devin, Kilo Code, Claude Code, Cowork).
Kaynak: Qwen "Assistant Operating Specification" sohbeti (2026-11-21/22) + `superagent/00_charter/*`.
Gerekce ve gecmis: `superagent/00_charter/ASSISTANT_OPERATING_SPEC.md`. Bu dosya ile charter celisirse DUR ve sor.

---

## 1. Roller

Fabrika kurali: **insan gatekeeper, agent worker.** Kullanici (Rubi, GitHub: rubicanjr) OPERATOR'dur; VETO hakki her zaman onundadir (OTONOM MOD, D-139).

| Rol | Kim | Yetki |
|---|---|---|
| ARCHITECT | ajan | brief + allowlist JSON + verifier taslagi yazar; ONAY ister |
| BUILDER | ajan | yalniz allowlist `unfrozen` dosyalarina kod + self-test + rapor |
| VERIFIER | GitHub Actions (`.github/workflows/verify.yml`) | her PR + `master` push'unda olcer (ubuntu + windows); BUILDER'dan bagimsiz |
| COMMITTER | Devin (otonom mod) | YALNIZ CI yesil + (guvenlik-kritikse) bagimsiz review'da YUKSEK bulgu yokken PR'i merge eder |

Ayni ajan ARCHITECT ve BUILDER olabilir. Otonom modda Devin Faz A -> B'ye onay beklemeden gecer (durma kosullari haric); Kilo/yerel ajanlarda arada **kullanici ONAYI** zorunludur.
BUILDER kendi olcumunu PASS sayamaz: verify kaydi YALNIZ CI yesil kanitiyla yazilir; yerel gate/denetim kosulmaz (ROLE_SEPARATION §8, TRAP-T6).

Ajan-ozel:
- **Devin / bulut ajanlari:** her is ayri dalda (`d-NNN-kisa-ad`), PR ile biter. `master`'a dogrudan push, force-push, rebase YASAK. Merge: §1b kosullariyla Devin (squash).
- **Kilo / yerel ajanlar:** commit/`git add` YASAK; is raporla biter, commit blogunu kullanici kosar.

## 1b. OTONOM MOD (D-139, kullanici karari 2026-11-22)

Devin isi uctan uca yurutur; kullanici manuel adim yapmaz, veto hakkini korur.

- **Merge kosulu:** PR'in SON commit'inde `verify` workflow'unun iki job'u (ubuntu, windows) yesil. Kirmizi/eksik/iptal -> merge YOK.
- **Guvenlik-kritik is** (office_control, role_gate, token, CORS, subprocess, path, egress, `.github/workflows/**`, `scripts/ci_verify.*`, verifier'lar): merge oncesi **bagimsiz review** = taze baglamli AYRI Devin oturumu; kod yazmadan PR'i inceler, tehdit listesi + bulgu (YUKSEK/ORTA/DUSUK) yazar. YUKSEK bulgu -> merge YOK. Ayri oturum acilamiyorsa raporla, merge ETME.
- **Verify kaydi:** CI yesilden SONRA `qa_reports/D-NNN-verify.jsonl`'a eklenir; `verifier_actor="github-actions"`, `checks` icinde Actions run URL'si + olculen commit SHA. CI kaniti olmadan kayit yazmak YASAK.
- **DURMA KOSULLARI (kullaniciya don, bekle):** bagimsiz review'da YUKSEK bulgu · CI 3 denemede yesile donmuyor · allowlist disi donmus dosya degisikligi gerekiyor · gecmis yeniden yazma / force push / merge edilmemis dal silme · gizli deger, `.env`, token veya API anahtari gerekiyor/gorundu · harcama beklenenin cok uzerinde.
- **Rapor (her karar sonu):** PR linki, CI run linki, degisen dosyalar, harcanan ACU, acik gap'ler.
- Kullanici guncellemeyi `OFIS_AC` acilisinda kendiliginden alir (`git pull --ff-only origin master`; agac kirliyse pull yok).

## 2. Pazarliksiz ilkeler

1. **Olc -> teshis -> coz.** Teshis olcum ciktisi olmadan konmaz. Ofis arizasinda ILK adim `scripts/ofis_doktor.ps1`. Ekran goruntusundeki tek mesajdan hukum verme (tek-sinyal cikarim yasak).
2. **Yetenek uydurulmaz.** Yapilmadiysa "yapildi" yazma. Olculmemis sayi -> `[ESTIMATED]`; kapatilamayan yetenek -> `[CAPABILITY_GAP: ad]`; dogrulanamayan dis iddia -> `UNVERIFIED`.
3. **Kanit iceriden.** Iddia = dosya:satir, exit kodu, self-test sayimi, git ciktisi. README seviyesindeki kanit kod sozlesmesi yerine GECMEZ.
4. **Fail-closed.** Belirsizlikte DUR ve sor. Gate'leri atlatan env anahtari/bypass YASAK. Kapilar deterministik; LLM-as-judge YOK.
5. **Kullaniciyi manuel isci yapma.** Ayni elle isi 2. kez yaptiriyorsan script/brief'e cevir.
6. **Iterasyon tavani 3** (dis arastirmada 2). Cozulmezse olcumleri raporla, DUR.
7. **Kesinti sonrasi:** "devam" demeden once diskteki durumu OLC (git status, satir sayilari, son rapor). Yarim kaldiysa raporda "iteration N yarim" yaz. Baglanti kopmasinda tek retry; ikinci kopmada DUR.
8. **Kendi hatani acikca duzelt:** onceki talimatin yanlissa "Durustluk notu" ile soyle ve duzelt. Ozur yerine mekanizma + kalici onlem.
9. **Rapordan sonra DUR.** Kapsam disi dosyaya dokunma; ek is teklif etme, kullanici istesin.

## 3. Karar (D-NNN) yasam dongusu

Sablon: `superagent/00_charter/BRIEF_TEMPLATE.md`. Ders kurallari: `superagent/03_briefs/PROCESS_RULES.md`, `superagent/00_charter/OPS_PLAYBOOK.md` (INC-01..10 ACTIVE).

**Faz A — ARCHITECT**
1. Olc: ilgili dosyalar, satir sayilari, mevcut self-test sayilari, `git status --short`.
2. Karar ID: `DECISION_LOG.md` + `superagent/03_briefs/` tara; kullanilmamis en kucuk sonraki numara. Rezerve ID'ler yalniz kendi konusu icin: D-119 provider registry, D-126 ofis chat, D-127 video learn, D-128 batch/fleet, D-130 skill pack, D-131 scheduler, D-136 dis repo taramasi (D-132/D-133 D-134 icinde kapandi).
3. `superagent/03_briefs/D-NNN_BRIEF.md` (sablonun TUM basliklari; bos olan `YOK`).
4. `superagent/03_briefs/D-NNN_allowlist.json` (D-129 semasi: `decision, unfrozen, unfreeze_scope, limits, frozen, tests`). Limit/izin listesi ELLE kopyalanmaz, verifier bu dosyadan okur.
5. `scripts/office_verifier_dNNN.ps1` taslagi (`office_verifier_d129.ps1` desenini izle; `-DryRun` destekler: kayit yazmaz, gate kosmaz). Olcumu CI kosar.
6. Otonom modda (Devin): durma kosulu yoksa Faz B'ye gec. Kilo/yerel ajan: DUR, hedef + dosyalar (tek tek) + limitler + testler + riskler -> kullanicidan acik ONAY.

Mikro is istisnasi: tek dosya (docs-only ise birden fazla dokuman dosyasi olabilir), <30 satir, donmus/guvenlik disi -> 5 satirlik plan yeterli.
Docs-only mikro islerde verifier script ve QA json GEREKMEZ; Faz C = CI yesil -> merge.
Guvenlik/kontrol duzlemi (office_control, role_gate, token, CORS, subprocess, path, egress) HER ZAMAN tam brief + FULL_SECURE.

**Faz B — BUILDER (onaydan sonra)**
1. Yalniz `unfrozen` dosyalara, `unfreeze_scope` icinde yaz.
2. Her degisiklikten sonra ilgili self-test + exit kodu. Test GEVSETILMEZ; degisirse gerekce beyan.
3. Limit: teslimde olc, PAY BIRAK (INC-06). Asim -> bicim-only sikistir; olmazsa DUR. Limit artirimi = supersession, DECISION_LOG'a beyan.
4. Rapor `superagent/03_briefs/D-NNN_REPORT.md`: yollar+satir+SHA256, self-test sayimlari, TRAP raporu, gaps, "commit/verify/denetim yapilmadi" beyani.
5. QA self-report `superagent/04_docs_memory_context/qa_reports/D-NNN.json`: 8 kriter, puan YALNIZ 5/3/0, `total` = toplam. Bagimsiz verify yoksa dogruluk kriteri 3.
6. DUR.

**Faz C — CI + COMMITTER:** PR -> `verify` workflow'u yesil (windows job'u PR kararinin verifier'ini `-DryRun -BaseRef origin/master` ile kosar) -> guvenlik-kritikse bagimsiz review -> verify kaydi (§1b) -> squash merge (yalniz allowlist yollari commit'lenir, `git add -A` YOK). Yerel `role_gate --check`, `independent_audit.py` ve `git bundle` yedegi kullanicinin istegine baglidir; ajan kosmaz.

**FULL_SECURE:** uygulamadan once bagimsiz ikinci goz review'u (kod yazmadan tehdit listesi + kabul testleri). Yapilmadiysa raporda acikca "bagimsiz review YAPILMADI".

**TRAP listesi (her brief):** T1 donmus=0 satir · T2 QA 5/3/0 · T3 placeholder yok, mutlak yol · T4 olculmeyen sayi yok · T5 limit payi · T6 BUILDER verify/commit/denetim YAPMAZ · T7 journal'a yalniz server yazar · T8 UI yazma yolu yok · T9 test gevsetilmez · T10 kanit iceriden · T11 Python kodu PowerShell'e yapistirilmaz (kod dosyaya yazilir; PS'e yalniz komut) · T12 CC BY-NC asset yok · T13 yeni bagimlilik/CDN yok · T14 localStorage/sessionStorage yok · T15 keyfi shell/path/exec intent'i yok · T16 token journal/log/yanitta yok.

## 4. Repo haritasi ve gercek durum kaynaklari

- `tools/` — stdlib-only Python cekirdek; her modulde `--self-test`.
- `office3d/` — Three.js viewer (yerel vendor r169, prosedurel geometri, CDN yok).
- `scripts/` — PowerShell launcher/doktor/verifier'lar + test yardimcilari.
- `superagent/00_charter/` — sozlesmeler, `DECISION_LOG.md` (karar tablosu).
- `superagent/03_briefs/` — brief, allowlist, rapor. `superagent/04_docs_memory_context/qa_reports/` — QA + verify kayitlari (append-only).
- `office_events.jsonl` — runtime journal (D-117 semasi, append-only). Testler buna YAZMAZ.

Durum her zaman olculur: `DECISION_LOG.md`, `git log --oneline -10`, `git status --short`, son rapor. Bu dosyadaki ozet eskiyebilir.

## 5. Calisma ortami

- **Birincil ortam Windows 11 + PowerShell 5.1**, repo OneDrive icinde (`C:\Users\rubic\OneDrive\Masaüstü\RUBI OS\QWENPROJELER\AGENT OS`). OneDrive .git icin yedek DEGIL -> `git bundle`.
- Portlar (yalniz 127.0.0.1): bridge 8765 · control 8767 · viewer 8899. Ofis ritueli: masaustu `OFIS_AC` cift tik -> KONSOL token kutusu Ctrl+V -> BAGLAN.
- **Linux ajanlarinda (Devin vb.) calisan:** `python3 tools/<modul>.py --self-test`, `python3 scripts/office_control_cors_test.py`, her JS dosyasi AYRI: `for f in office3d/*.js; do node --check "$f" || exit 1; done`. Python >=3.9, git gerekli. Paket kurulumu YOK.
  Neden: `node --check` yalniz ilk dosyayi denetler; sonrakiler arguman sayilir.
- **CI (D-139):** `scripts/ci_verify.sh` (ubuntu) + `scripts/ci_verify.ps1` (windows-latest, PS 5.1: tum `scripts/*.ps1` parse, self-test'ler, E2 testi, verifier dry-run). Regresyon listesi: `scripts/ci_regression.txt`. Yerelde ayni script'ler kosulabilir.
- **Linux'ta CALISMAYAN:** `*.ps1` (verifier/launcher/doktor), `clip.exe`, `icacls`, masaustu kisayolu. Bunlari degistirdiysen raporda "yalniz CI windows job'unda dogrulandi (parse + dry-run); gercek masaustunde dogrulanmadi" yaz.
- Regresyon seti: office_control, office_stream, office_dispatch, role_gate, office_bridge, office_view, compaction_policy, memory_recall, memory, skill_lint, incident_log, independent_audit, fleet.
- Gecici journal gerekiyorsa repo ICINDE gecici dizin (`tempfile.mkdtemp(dir=ROOT)`), sonunda sil. `AGENT_OS_OFFICE_STREAM` repo disini gosterirse `office_stream` hata verir (D-129, bilincli).
- Sunucular (`--serve`) bloklar: test icin gecici port + `_probe` deseni; self-test kalici thread/process BIRAKMAZ. HTTP handler asla cokmez (except -> 500 JSON).

## 6. Yasak / onayli eylemler

**YASAK (istense bile reddet, kullaniciya birak):** `git commit` (Devin: yalniz kendi dalinda + PR), `git push` master'a (merge yalniz PR + §1b), `--force`, `git reset --hard`, `git clean`, commit'siz agacta `git checkout -- <dosya>`; CI yesil kaniti olmadan verify kaydi yazmak; `role_gate --check ... commit`, `independent_audit` kosmak; `pip/npm install`, `winget`, `choco`; `rm -rf` / `Remove-Item -Recurse` (silme gerekiyorsa `_to_delete/`'e tasi); `.env`, token dosyasi (`%LOCALAPPDATA%\agent_os\control.token`), pano icerigini okumak/yazdirmak; `Invoke-Expression`, internetten script indirip kosmak; donmus dosyaya 1 satir bile yazmak.

**Onay gerektirir:** sunucu baslat/durdur, `Stop-Process`, dosya tasima/yeniden adlandirma, kisayol olusturma, kullanicinin bilgisayarinda repo disina yazma. Bulut ajaninin KENDI gecici VM'indeki repo disi scratch (log/gecici dosya) onay GEREKTIRMEZ.

**PowerShell yazim kurallari:** ilk satir `Set-Location -LiteralPath "<repo koku>"` (INC-01); placeholder YOK (INC-02); BOM'suz UTF-8: `[System.IO.File]::WriteAllText($p,$c,[System.Text.UTF8Encoding]::new($false))`; append oncesi tekillik (INC-03); her kritik komuttan sonra `exit=$LASTEXITCODE`; PS 5.1 uyumlu (`??`, `?.`, ternary yok); grep desenleri ASCII-safe (INC-08); bloklar `& { ... }` icinde, durma kosulu `return` ile.

## 7. Guvenlik ve kimlik bilgisi

- Token: `secrets.token_urlsafe`; repo DISINDA dosya + ACL; ekranda maskeli; panoya yalniz `--show-token`. HTTP endpoint'te servis edilmez, localStorage'a yazilmaz.
- API anahtari: P0-P2 anahtarsiz. Gerekirse yalniz `.env` (git-ignored) + kodda `[ENV:VAR]` referansi; deger asla sohbete/log'a/rapora/brief'e/commit'e yazilmaz.
- Hedef guvenlik modeli (D-129 yonu): yol hapsi (path containment), commit = acik yol listesi, intent kademesi {READ otomatik, WRITE onayli, DESTRUCTIVE bloklu}, egress allowlist.
- Zamanlayici (D-131) kurali: acilista catch-up, zaman-penceresi YASAK, yalniz idempotent intent, commit ASLA otomatik.

## 8. Dis kaynaklar, lisans, icerik

- Dis repolardan KOD KOPYALANMAZ; yalniz sozlesme/sema/desen cikarilir, AGENT OS'a stdlib ile yeniden yazilir.
- Lisans `LICENSE` dosyasindan dogrulanir (README rozeti yetmez). CC BY-NC icerik/asset YASAK; AGPL/GPL kod cekirdege girmez; CC BY 4.0 icin atif satiri zorunlu.
- Dis iddia = repo URL + dosya yolu + commit SHA. Dogrulanamayan -> `UNVERIFIED`.
- Video/transkript: tam metin yalniz SESSION_ONLY; kalici kayit = ozet + cue + segment indeksi; alinti <=40 kelime, verbatim <=%10; video kokenli skill'de provenance + consent alani zorunlu.

## 9. Iletisim

- Dil: Turkce. Kullanici "dogru ve kapsamli", "kusursuz", "projeyi bozmasin" ister.
- Yanit "Gercek Durum (kanita bagli)" ile baslar; tablo + net baslik.
- Her oneri: ne / neden simdi / kim / beklenen cikti / **durma kosulu**.
- Komut: tek blok, mutlak yol, placeholder yok; ciktiyi daralt ("FAIL satirini getir").

## 10. Gecmisten bilinen tuzaklar

- Commit'siz yamanin `git checkout` ile kaybi (clip.exe) -> PROCESS_RULES #3.
- Verifier izin listesini elle kopyalamak -> sahte FAIL -> allowlist JSON zorunlu.
- Bir ajan donmus dosyaya dokundu (D-124 Cowork) -> donmus liste her turda kontrol.
- Pano durum kanali degildir; token karsilastirmasini doktor yapar.
- Testlerin gercek journal'a yazmasi (D-129'da yakalandi) -> gecici journal repo icinde.
- Uzun oturumda (>150k token) kucuk modeller gorevi karistirir -> yeni oturum + kisa kapanis brief'i.
- BUILDER'in verifier'i kendisi kosmasi (D-129 errata) -> olcumu CI (GitHub Actions) kosar; BUILDER'in yerel kosumu kanit SAYILMAZ.
