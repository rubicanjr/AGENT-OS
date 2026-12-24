# D-267 BAGIMSIZ GUVENLIK INCELEMESI

## Gercek Durum (kanita bagli)

Incelenen SHA: 1f622bd42eb13552a28415aa0abaaf062e9a6aec (base 731363e). Diff 12 dosya, +563/-1.
Degisen dosyalarin tamami okundu: tools/office_control.py, office3d/office3d_chat.js, tools/test_gizli_girdi.py,
scripts/office3d_d267_test.mjs, scripts/ci_verify.sh, scripts/ci_regression.txt, scripts/ci_protected_paths.txt,
scripts/office_verifier_d267.ps1, D-267_BRIEF.md, D-267_REPORT.md, D-267_allowlist.json, qa_reports/D-267.json.

Olculen gercekler:
- `_gizli(body)` `run_intent` govdesinin ILK calisan adimidir (tools/office_control.py:281-282), `body.copy()` sonrasi,
  `kind` dogrulamasindan, onaydan, gunluk yazimindan ve alt surecten ONCE. Tum yazma niyetleri (emit, commit, chat,
  pilot close/review/stop) bu tek kapidan gecer (tools/office_control.py:519).
- Tek istisna yuzey: `/pilot` POST salt-okunur modlari (`detail`, `review`, kart lookup) `run_intent`'i ATLAR
  (tools/office_control.py:479-511). Bu yollarda serbest metin alani yok; `task_id` `pilot.TASK`/`TASK_GEN` ile
  dogrulanir. Bugun sizinti yok, ama `_gizli` kapsamayan ikinci bir giris yuzeyi olarak duruyor.
- Muafiyet (`approval`, `detail_nonce`) yalniz UST seviye anahtarlar icin gecerli (tools/office_control.py:267);
  ic ice sozluklerde bu adlar da taranir. `authorize` bu iki alani `body.pop` ile cikarir ve yalniz kalan govdenin
  SHA256 ozetini karsilastirir (tools/office_pairing.py:234-254); `detail_nonce` `NONCE_RE.fullmatch` ile bicim
  dogrulamasindan gecer (tools/office_pilot.py:258). Yani muafiyet serbest metin tasiyamaz.
- Ret yaniti sabit `GIZLI` metnini `tail` olarak doner (tools/office_control.py:63, 282); deger yanita, gunluge ve
  servis ciktisina konmaz. Konsol/sohbet bu metni `textContent` ile basar; `office3d_chat.js` ve
  `office3d_console.js` icinde `innerHTML` YOK (grep bos dondu) -> yeni `tail` gosterimi HTML enjeksiyonu acmiyor.
- `has_secret` = `mask_strict` farki, yani DAR kume (tools/redaction.py:46-48). Brief'teki `tanimsiz_bicim` gap'i
  (JWT, `api_key=`) bu kodla tutarli: gercekten reddedilmiyor.
- Acil durdurma yolu: `durdur.ALANLAR` kapali kume (mode, journal_id, event_seq, event_sha256, source_sha)
  (tools/office_pilot_durdur.py:18); serbest metin yok. `_gizli` durdurma yolundan once kosar, fakat bu alanlar
  hex/kimlik bicimli oldugu icin yanlis ret pratikte beklenmiyor (rapor: 200k rastgele SHA256 -> 0 ret).
- Verifier sablonu: `diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d267.ps1` yalniz 2 satir
  (baslik + `$did`) farki verdi -> "D-139 sablonu, yalniz karar kimligi" iddiasi DOGRU.
- `ci_gate.py` `--frozen-only` ve `--allowlist` secenekleri mevcut (scripts/ci_gate.py:589-590); verifier'in
  cagirdigi arayuz gercek.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Gizli degerin gunluge/yanita sizmasi | tools/office_control.py:281-282 | `_gizli` run_intent basinda, sabit `tail` metni | Dar kume: JWT / `api_key=` kacar (beyanli gap) |
| Kapi atlatma (denetimi devre disi birakma) | tools/office_control.py:519 | Tek giris noktasi `run_intent` | `/pilot` salt-okunur modlari kapsam disi (serbest metin yok) |
| Muafiyet alanlariyla serbest metin kacagi | tools/office_control.py:267 | `authorize` pop + digest, `NONCE_RE` | Yok olculdu; ust seviye disinda taranir |
| Yanit uzerinden XSS | office3d/office3d_chat.js:47-51, 86 | `textContent` tabanli `mk()`; `innerHTML` yok | Yok |
| Acil durdurmanin yanlis retle bloklanmasi | tools/office_control.py:281 vs office_pilot_durdur.py:18 | Kapali alan kumesi, hex kimlikler | Dusuk; bypass yok (fail-closed) |
| Yeni testin kosulmamasi | scripts/ci_verify.sh:58, scripts/ci_regression.txt:2 | Regresyon listesi buyudu, gate kuculmeyi reddeder | Test listesi PR tarafindan yazilir (beyanli gap sinifi) |
| Kayit butunlugu (verify/review) | scripts/office_verifier_d267.ps1:1-121 | D-139 sablonu bayt-esit, `-DryRun` kayit yazmaz | Bu PR'da review kaydi ve DECISION_LOG satiri YOK (bulgu degil, kapanis isi) |

## B) Bulgular

O-1 · ORTA · tools/office_control.py:281-282 + tools/redaction.py:46-48
Senaryo: `has_secret` dar kume olmakla birlikte `-` iceren ve buyuk harf/rakam karisik sozcukleri reddediyor.
`task_id`/`action`/`detail` alanlari `TASK_RE`/`ACT_RE`/`SAFE_RE` geregi `-` kabul ediyor
(tools/office_control.py:21-22). Ornek: `desk-Setup2024`, `risk-Analizi2024x` bicimli mesru bir gorev kimligi
400 `message_contains_secret` alir; onay penceresi de dusurulur (reject -> `pairing.authorize(session, {}, False)`).
Kontrol duzleminde geri donusu olmayan bir ret; bypass yok. Rapor bunu "Bilinen yanlis ret" olarak beyan ediyor,
yani yeni bilgi degil, ama operatorun isini durdurabilen bir davranis.
Onerilen duzeltme: ret kararini yalniz `has_secret` ile degil, alan bazli bir on-kontrolle birlestir (ornek:
`task_id`/`action` icin `has_secret` yerine yalniz servis anahtari esitligi + `mask_strict` farki olan
"deger-benzeri" alt kume), ya da 400 yanitina "bu bir yanlis retse alan adini degistirin" yonlendirmesi ekle.

O-2 · DUSUK · tools/office_control.py:479-511
Senaryo: `/pilot` POST salt-okunur modlari (`detail`, `review`, kart lookup) `run_intent`'i atlar, dolayisiyla
`_gizli`'den gecmez. Bugun bu yollarda serbest metin alani yok (`task_id` regex ile dogrulanir), sizinti olculmedi.
Risk, ileride bu uclara serbest metin alani eklenirse denetimin sessizce atlanmasidir.
Onerilen duzeltme: `_gizli` cagrisini `do_POST` icinde `/pilot` dalindan once, govde okunduktan hemen sonra
tek noktaya tasi (tek kapı garantisi), ya da `/pilot` dalina ayni kontrolu ekle.

O-3 · DUSUK · superagent/03_briefs/D-267_allowlist.json:57-60 + scripts/ci_verify.sh:58
Senaryo: Verifier'in `tests` listesi `["office_stream", "journal_sha_unchanged"]`; yeni `test_gizli_girdi`
verifier tarafindan kosulmuyor, yalniz PR tarafindan yazilabilen `ci_verify.sh`/`ci_regression.txt` uzerinden
kosuyor. Karar kapisi regresyon listesinin KUCULMESINI engeller ama ICERIGINI dogrulamaz; bu, beyanli
`ci_tanimi_pr_icinden` gap'inin sinifidir ve PR exposure'i artirmiyor (rapor bunu acikca yaziyor).
Onerilen duzeltme: yeni test modulunu verifier `tests` listesine de ekle (cift olcum, maliyeti dusuk).

O-4 · DUSUK · tools/office_control.py:266-272
Senaryo: `_gizli` yalniz `str` degerleri denetler; `bytes`, sayi ve diger tipler sessizce atlanir. Bugun
`json.loads` ciktisi yalniz JSON tipleri uretir ve `bytes` olusmaz, fakat ileride bir alan `bytes`/base64
olarak islenirse denetim gorunmeden bosluk verir.
Onerilen duzeltme: `bytes` icin `decode("utf8","replace")` ile tarama, diger tipler icin acik `continue` ve
yorum satiri.

D-1 · DUSUK · tools/office_control.py:282
Senaryo: Ret, bekleyen onayi da dusurur (`reject` -> `authorize(session, {}, False)`); kullanici gizli degeri
yapistirdiginda onay penceresini kaybeder ve islemi bastan baslatmak zorunda kalir. Rapor bunu beyan ediyor.
Onerilen duzeltme: ret yolunda onayi dusurmeyip yalniz reddet (onay zaten icerik ozetine bagli oldugu icin
degisen govde 409 alir).

D-2 · DUSUK · tools/office_control.py:16
Senaryo: `from redaction import has_secret` modul ustunde; `tools/redaction.py` yoksa kontrol servisi hic
acilmaz. Fail-closed oldugu icin guvenlik acisindan dogru yon, ama D-261 merge edilmeden bu PR merge edilirse
ofis kontrol duzlemi tamamen duser. Brief bunu beyan ediyor ("D-261 once ya da birlikte merge edilmelidir").
Onerilen duzeltme: yok (beyanli ve dogru); yalniz merge sirasinin operator tarafindan dogrulanmasi gerekir.

UNVERIFIED (kosulmadi): `python3 tools/test_gizli_girdi.py --self-test` ve `node scripts/office3d_d267_test.mjs`
bu incelemede KOSULMADI (yalniz salt-okunur komut izni vardi; test kosumu reddedildi). Rapordaki 8/8 ve 3/3
sayilari ve "11 bilerek konan hata yakalandi" iddiasi UNVERIFIED. Windows/PS 5.1 verifier davranisi ve gercek
tarayici davranisi da UNVERIFIED.

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- GO-1 (ORTA, D-24x aday): `/pilot` POST salt-okunur modlari `run_intent`'i atlayan ikinci bir giris yuzeyi
  (tools/office_control.py:479-511). Bu PR'da exposure artmiyor (serbest metin yok), ancak "tum istekler tek
  denetim kapisindan gecer" garantisi bugun yapisal olarak dogru degil.
- GO-2 (ORTA, D-24x aday): karar kapisinin olctugu test listesi ve `ci_verify.sh` PR tarafindan yazilir
  (beyanli `ci_tanimi_pr_icinden`). Bu PR'da koruma zayiflamiyor; yine de "yeni test gercekten kosuyor"
  garantisi mekanik degil, operator denetimine bagli.
- GO-3 (DUSUK, D-24x aday): `has_secret` dar kume oldugu icin JWT ve `api_key=` bicimleri hala gunluge
  girebiliyor (beyanli `tanimsiz_bicim`). Kalip genisletmesi D-261'in isi; bu PR'i bloklamaz.

## C) Sonuc

YUKSEK: 0 ORTA: 1 DUSUK: 5

Incelenen tam SHA: 1f622bd42eb13552a28415aa0abaaf062e9a6aec (base 731363e).
Merge tavsiyesi: YUKSEK bulgu yok; O-1 disindaki bulgular DUSUK ve beyanli. Ancak iki operator kosulu var:
(1) `tools/redaction.py` (D-261) bu PR ile ayni anda veya once merge edilmis olmali, aksi halde kontrol servisi
acilmaz; (2) korunan yola dokunan PR oldugu icin `qa_reports/D-267-review.json` + `D-267_INDEPENDENT_REVIEW.md`
ve `DECISION_LOG.md` D-267 satiri kapanistan once eklenmeli. Bu iki kosul saglanirsa merge edilebilir;
O-1 icin ayri bir D-24x duzeltme karari onerilir.

## D) KANIT

komut: git log --oneline -3 && git rev-parse HEAD && git diff --stat 731363e HEAD | exit: 0
komut: grep -n "run_intent\|def do_POST\|def _intent\|/intent" tools/office_control.py | head -60 | exit: 0
komut: sed -n 460,540p tools/office_control.py | exit: 0
komut: sed -n 274,300p tools/office_control.py | exit: 0
komut: grep -n "detail_nonce\|approval" tools/office_control.py | head -40 | exit: 0
komut: grep -rn "detail_nonce" tools/ office3d/ | head -20 | exit: 0
komut: grep -n "SAFE_RE\s*=\|TASK_RE\s*=\|ACT_RE\s*=\|STATUS_RE\s*=\|ROLE" tools/office_control.py | head -20 | exit: 0
komut: ls tools/redaction.py && grep -n "def has_secret" -A 12 tools/redaction.py | exit: 0
komut: grep -rn "durdur\|stop" tools/office_control.py | sed -n 1,25p | exit: 0
komut: grep -n "ALANLAR\s*=\|BEYAN\s*=\|def niyet" -A 6 tools/office_pilot_durdur.py | head -40 | exit: 0
komut: grep -n "function push" -A 8 office3d/office3d_chat.js | exit: 0
komut: grep -n "innerHTML" office3d/office3d_chat.js office3d/office3d_console.js | head | exit: 0
komut: grep -n "def authorize" -A 22 tools/office_pairing.py | exit: 0
komut: grep -n "print(\|stderr\|emit(\|json.dump" tools/office_pairing.py | head -20 | exit: 0
komut: grep -n "frozen-only\|add_argument" scripts/ci_gate.py | head -20 | exit: 0
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d267.ps1 | head -40 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
