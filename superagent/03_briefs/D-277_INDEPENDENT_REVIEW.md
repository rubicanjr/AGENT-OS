```text
Gercek Durum (kanita bagli)

Incelenen tam SHA: 501c20eea95c2804714a981e73ce12dfc60eeed6
Base: 65afb9cb36bcc66029eb393a45913fcdecd09c72
reviewer_model: deepseek-v4.1-flash ailesi, (deepseek-v4.1-flash-free @ 100milionseek.top / deepseek-ai/deepseek-v4.1-flash-1214 @ api.eu.munito.ai; tur basina hangisinin yanitladigi transcript kaydinda)
builder_model: devin/swe-2.1

Olculen kapsam: git diff --no-renames --name-status base...head = 14 dosya, hepsi D-277_allowlist.json unfrozen listesinde; M/A disi rename, silme, harf varyanti yok. Degisen dosyalar:
office3d/office3d_anim.js, office3d/office3d_console.js, tools/office_pilot_durum.py, tools/test_pilot_durum.py, scripts/office3d_d277_test.mjs, scripts/ci_verify.sh, scripts/ci_regression.txt, scripts/office_verifier_d277.ps1,
superagent/03_briefs/D-277_{BRIEF,REPORT,INDEPENDENT_REVIEW}.md, superagent/03_briefs/D-277_allowlist.json, superagent/04_docs_memory_context/qa_reports/D-277.json, D-277-review.json.
D-277 disi kod tasinmamis; ofis kontrol/ag/token/workflow dosyalarinda degisiklik yok.
Olculen ifadeler: SINIR["yetki"]=(288,300) -> 288*300=86400 sn=24 saat, 300 sn=5 dk; metin ve test R12 ile uyumlu (test_pilot_durum exit 0, 14 test). ci_verify.sh'e eklenen `node scripts/office3d_d277_test.mjs` dosyasi mevcut; ci_regression 13->14 (artis, azalma yok).
Kapi durumu: DECISION_LOG.md'de D-277 satiri YOK (grep exit 1); PR'daki D-277-review.json reviewed_sha=270a700 bu repoda cozulmuyor (git rev-parse exit 128). Bu iki nedenle gate fail-closed kirmizidir; merge oncesi kapanis kaydi ve bu head'e ait taze review sart.

## A) Tehdit listesi
| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi/verifier fail-open | scripts/ci_verify.sh:57; scripts/office_verifier_d277.ps1:1-121 | verifier sablon kopyasi; bos cikti+exit0 FAIL; -DryRun kayit yazmaz; base ci_gate.py degismedi | Windows/PS dry-run bu VM'de kosulmadi: UNVERIFIED |
| Kapinin girdilerini PR'in yazmasi | D-277_allowlist.json; ci_regression.txt | regresyon tabani base/trust ile karsilastirilir; allowlist disi her yol reddedilir | allowlist tests listesi degisen testleri kapsamiyor: O-2 |
| Donmus dosyanin gizli degisimi | tum diff | --no-renames, harf duyarli, casefold cakisma kontrolu | Olculen ihlal yok |
| Kullanici makinesinde kod | office3d_console.js:223-230; office3d_anim.js:119 | yalniz sabit metin/posePrev; token, subprocess, CORS, egress, otomatik guncelleme yok | Anim/test davranisi node yoklugundan UNVERIFIED |
| Kayit butunlugu | qa_reports/D-277-review.json:5; D-277_INDEPENDENT_REVIEW.md:4; DECISION_LOG.md | review kaydi gate'te reviewed_sha cozumlenmeli ve head'in atasi olmali; append-only kontrolleri | Eski review kaydi bu head'i kapsamiyor: O-1; DECISION_LOG satiri eksik, kapi kirmizi |
| Workflow / tedarik zinciri | .github/workflows/verify.yml (diff yok) | action pin'leri mevcut; gate job PR kodu kosmaz; token yalniz gate/promote | Delta yok; risk artmadi |
| Metin dogrulugu / yonlendirme | office3d_console.js:223-230; office_pilot.py:777,813; office_pilot_durdur.py:272 | "Gonderilmedi" claim/fetch oncesi Busy icin dogru; Durdur kendi notunu kullanir | Genel pilot_busy kapsami / test pin eksigi: O-3, O-4 |

## B) Bulgular
O-1 · ORTA · superagent/04_docs_memory_context/qa_reports/D-277-review.json:5; superagent/03_briefs/D-277_INDEPENDENT_REVIEW.md:4
Senaryo: PR diff'i, eski head'e ait D-277-review.json ve D-277_INDEPENDENT_REVIEW.md'yi yeni dosya olarak ekliyor; kayit reviewed_sha=270a700df0ac291c391276f2e416a725577124e3 diyor. Bu SHA bu repoda cozulmuyor (git rev-parse --verify exit 128), head 501c20e'nin atasi degil. Gate check_review bu nedenle FAIL verir; merge edilirse yanlis "bagimsiz review yapildi" izlenimi kalir. Kayit sahteciligi kanitlanmadi; fail-closed oldugu icin YUKSEK yapilmadi.
Duzeltme: eski review artefaktlari bu PR'dan cikarilmali/degistirilmeli; bu inceleme tamamlandiktan sonra yeni D-277-review.json + ozgun D-277_INDEPENDENT_REVIEW.md, reviewed_sha=501c20e (veya kapanis commit'i) ve report_sha256 esit olacak sekilde eklenmeli; gate yesil olmadan merge edilmemeli.

O-2 · DUSUK · superagent/03_briefs/D-277_allowlist.json:57-60
Senaryo: allowlist `tests` listesi yalniz ["office_stream","journal_sha_unchanged"]; degisen davranisin testleri (`test_pilot_durum`, `office3d_d277_test`) verifier dry-run'inda kosulmuyor, yalniz ci_verify.sh ubuntu job'unda kosuyor. Verifier "self-test gecti" kaydi bu PR'in davranis testlerini kapsamaz; ileride verifier-only bir kosuda bu testler atlanabilir.
Duzeltme: allowlist tests listesine `test_pilot_durum` ve `office3d_d277_test` (veya ilgili modul test adlarini) ekleyin; sablon genelinde ayri karar.

O-3 · DUSUK · scripts/office3d_d277_test.mjs:36
Senaryo: B1 "Gönderilmedi: açık kalmış bir kart var", "başka bir istek işleniyor", "kart onay sırasında değişti", "Önce açık karta bakın", "bitmesini bekleyin" parcalarini pinliyor; "hâlâ çalışıyorsa" ve "sonra yeniden gönderin" ve tam cumle sonu pinlenmiyor. Metin yarim kalacak sekilde degistirilse B1 yine gecebilir. Olcum gevsetilmedi (eski kodda B1 duser), fakat kapsam eksik.
Duzeltme: B1'de MESGUL'un tamamini ya da kalan parcalari da `includes` ile dogrulayin.

O-4 · DUSUK · office3d/office3d_console.js:224-230; tools/office_pilot_durdur.py:272
Senaryo: render() her `body.error === "pilot_busy"` icin "Gönderilmedi" yazar. `office_pilot.submit/_gonder` icin Busy claim/fetch oncesi (office_pilot.py:777,813) dogru; ancak `office_pilot_durdur.py:272` de `pilot_busy` donduruyor (Durdurma suruyor). Durdur UI kendi notunu kullaniyor (olculdu), fakat baska bir cagri yolu bu 409'u render()'a dusururse metin yanlis "Gönderilmedi" der. Bu diger yollar UNVERIFIED (kosulmadi).
Duzeltme: sunucu pilot_busy ile neden alanini ayirsin (mesgul_nedeni) veya render mesaji yalniz submit kaynakli pilot_busy'ye baglansin; Durdur yolunun render'a dusmedigini testle sabitleyin.

## C) Sonuc
YUKSEK: 0 ORTA: 1 DUSUK: 3
Incelenen tam SHA: 501c20eea95c2804714a981e73ce12dfc60eeed6
BIR KEZ: YUKSEK: 0 ORTA: 1 DUSUK: 3

Kosulan komutlar ve cikis kodlari (en az 3):
- git rev-parse HEAD -> 501c20eea95c2804714a981e73ce12dfc60eeed6, exit 0
- git diff --no-renames --name-status 65afb9c...501c20e -> 14 dosya (M/A), exit 0
- python3 tools/test_pilot_durum.py --self-test -> Ran 14 tests OK, exit 0
- grep -n "D-277" superagent/00_charter/DECISION_LOG.md -> esleme yok, exit 1
- git rev-parse --verify 270a700df0ac291c391276f2e416a725577124e3^{commit} -> fatal, exit 128
- node scripts/office3d_d277_test.mjs -> node: not found, exit 127
- sha256sum ... (D-277 dosyalari) -> rapor tablosundaki SHA256'lar esit, exit 0
- wc -l ... (limit kontrolu) -> tum dosyalar allowlist limitleri altinda, exit 0
- git diff --no-index scripts/office_verifier_d139.ps1 scripts/office_verifier_d277.ps1 -> D-139->D-277 farki, exit 1

UNVERIFIED listesi:
- scripts/office3d_d277_test.mjs B1-B4, A1-A3 (node yok; exit 127) — UNVERIFIED (kosulmadi)
- Windows PowerShell 5.1 verifier dry-run / office_verifier_d277.ps1 parse — UNVERIFIED (kosulmadi)
- Gercek Chrome/GLB sahnesi, canli saglayici, UI etkilesim ve gorsel animasyon — UNVERIFIED (kosulmadi)
- Tam `bash scripts/ci_verify.sh` (node yok) — UNVERIFIED (kosulmadi)
- `render()`'a dusen baska `pilot_busy` cagri yollari (Durdur disinda) — UNVERIFIED (kosulmadi)
- `verifier_copy_check.py` calistirilmadi (arac reddetti) — UNVERIFIED (kosulmadi)

Merge tavsiyesi: HEMEN MERGE YOK. Bagimsiz inceleme raporu ve kaydi bu head (501c20e) icin tazelenmeden, DECISION_LOG D-277 kapanis satiri eklenmeden ve gate uc job (ubuntu/windows/gate) yesil olmadan merge edilmemeli. O-1 ORTA kapanis oncesi duzeltilmeli; O-2/O-3/O-4 takip maddesi olarak kapatilabilir.
```