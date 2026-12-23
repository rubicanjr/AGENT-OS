# D-245 BAGIMSIZ GUVENLIK INCELEMESI (uygulama sonrasi, tam kapsam)

## Gercek Durum (kanita bagli)

Incelenen tam SHA: `e67aaa1b1e8c9919f1cd8290c87b39839b5aab3b` (base `d-244-kalici-oturum-anahtari`). `git rev-parse HEAD` bu SHA'yi dondurdu.

Olculen degisiklik (10 dosya, +451/-11) ve satir/limit durumu (`wc -l` + allowlist `limits`):
- `tools/office_pairing.py` 324 / limit 330 — `_publish_revoke` (`:83-95`), `revoke_all` sirasi yayin→sil→yayin (`:98-108`), `Pairing.__init__` `revoke_path="auto"` + `store` varken `None` → `ValueError` (`:110-115`).
- `tools/office_control.py` 699 / limit 700 — `make_server(..., revoke_path="auto")` (`:447`), `main()` artik parametreyi elle gecmiyor (`:692`). Davranis esdeger: `"auto"` = `dirname(store)/pairing.revoked` = `revoke_path()` (`office_pairing.py:47-48`).
- `tools/test_pairing_store.py` 369 / limit 370 — 4 yeni test (R1 `:236-246`, R2 `:248-256`, R3 `:258-263`, R5 `:265-277`); mevcut testler DEGISTIRILMEDI (diff yalniz ekleme).
- `scripts/ci_regression.txt` 29 / limit 35 — `test_pairing_store 19 -> 23`; `grep -c "    def test_"` = 23 → taban gercek test sayisiyla TUTARLI, kuculme yok.
- `scripts/office_verifier_d245.ps1` 121 / limit 130 — d139'a gore `diff` yalniz 2 satir (baslik + `$did`), `diff_exit=1` → "bayt-esitse korunan yol sayilmaz" kuraliyla uyumlu, kapida zayiflatma YOK.
- `D-245_BRIEF.md` 78/100, `D-245_REPORT.md` 35/70, `D-245_allowlist.json` 39. Tum limitler TUTUYOR, pay birakilmis (T5).
- SHA256'lar (`sha256sum`) REPORT.md tablosuyla BIREBIR: pairing `22f0b7ba…`, control `763a1fe7…`, test `9ad7b7ed…`, regression `2d3e22c2…`, verifier `f45237a2…`.
- QA json toplami dogru: 3+5+5+5+5+5+5+3 = 36; `dogruluk=3` bagimsiz verify yokluguna uygun.

Kapi butunlugu (madde 1-3):
- Kapi girdileri PR'in kendisi tarafindan YAZILMIYOR: `scripts/ci_gate.py`, `scripts/ci_protected_paths.txt`, `.github/workflows/**`, `scripts/ci_verify.*` diff'te YOK. `ci_gate.py:35` girdileri `origin/master`'dan okur.
- Allowlist `tests` listesindeki uc modul de regresyon tabaninda; `ci_gate.py:479-493` bunu mekanik olcer (tabansiz test listesi bos-beyan kapisi kapali).
- Verifier fail-open kapatmasi korunmus: bos cikti + exit 0 artik FAIL (`office_verifier_d245.ps1:88-92`); `-DryRun` kayit yazmaz/gate kosmaz; `github-actions` etiketi yerel verifier'da REDDEDILIYOR (`:9`).
- Donmus dosya kacagi yok: `office3d/**`, `office_pilot*.py`, `.github/workflows/**` diff'te yok; rename/silme/harf varyanti yok (1 yeni dosya + 9 duzenleme/ekleme).

On-inceleme (O-1..O-8) kapanis durumu — kodla olculdu:
- O-1 KAPANDI: ilk yayin silmeden ONCE kosuyor (`office_pairing.py:99`), basarisizsa hicbir dosya silinmiyor; R1 testi `os.replace` ve `os.utime` hatalarini ayri ayri enjekte edip dizin icerigini bayt bayt karsilastiriyor ve acik oturumun yasadigini dogruluyor (`test_pairing_store.py:236-246`).
- O-2 KISMEN KAPANDI: `StoreKeyTests.setUp` `TDIR_ENV`'i gecici dizine yamaliyor (`test_pairing_store.py:146`), dolayisiyla R2'deki `make_server(port=0)` gercek dizine dokunmuyor. Ancak `scripts/office_control_cors_test.py:49` `TDIR_ENV` yamalamadan `make_server(0, TOK, ...)` cagiriyor → `Pairing` gercek kullanici token dizinine baglaniyor (yalniz `lstat`, yazma yok; `store="auto"` okumasi PR oncesinde de vardi). Kalan risk D-1.
- O-3 KAPANDI: R3 artik gercek kod yolunu (`_publish_revoke`) 4 kez kosup 4 farkli 2 sn kovasi olcuyor (`test_pairing_store.py:258-263`); inode'a bagli ulasilamaz senaryo terk edilmis.
- O-5 KAPANDI: yayin silmeden once oldugu icin "silme ile yayin arasinda acik servis store'u eski indekslerle geri yazar" penceresi kapanmis; R5 testi arada acilan servisin iptali gordugunu dogruluyor (`:265-277`).
- O-6 KAPANDI: `store` varken `revoke_path=None` → `ValueError` (`office_pairing.py:110-111`), R2 testi bunu olcuyor (`:249-250`).
- O-7 KAPANDI: limitler gercek boyuta cekilmis (verifier 400→130, brief 90→100/78, rapor 70/35).
- O-8 KAPANDI: `[CAPABILITY_GAP: iptal_damgasi_dosya_sistemi]` ve "iptal istek aninda olculur; bos servis bir sonraki istege kadar bellekte yasar" beyanlari brief'te mevcut (`D-245_BRIEF.md:60-63`).

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| T-1 iptal basarili gorunup etkisiz kalir | `tools/office_pairing.py:83-108` | ilk yayin silmeden once; hata → hicbir silme yok; ikinci yayin arada acilan servisi dusurur | DUSUK: ikinci yayin hatasinda dosyalar silinmis olur ama ilk yayin zaten oturumlari dusurmus (fail-closed) |
| T-2 damga mtime'i gelecege kayar | `tools/office_pairing.py:88-90` | yalniz esitlik karsilastirilir (`:204-207`), sure hesabinda kullanilmaz | DUSUK: her iptalde +2 sn sinirsiz ileri drift (D-2) |
| T-3 token dizinine yazan aktor damgayi degistirir/siler | `tools/office_pairing.py:51-56` | damga degisirse `sessions`+`store_key` rotasyonu (fail-closed) | Kabul: ayni aktor `pairing.key`'i de okur; yeni yetki yok |
| T-4 testler gercek kullanici dizinine baglanir | `scripts/office_control_cors_test.py:49` | `lstat` disinda yazma yok; `store="auto"` okumasi PR oncesinden var | DUSUK: izolasyon eksik, determinizm riski sinirli (D-1) |
| T-5 iptal sonrasi ayni surecte acilan oturum kalici sanilir | `tools/office_pairing.py:202-207` | `store_key` gecici rastgele degere doner, diske yazilmaz | Kabul: N-6 beyani dogru, restart'ta duser |
| T-6 yarim iptalde canli servis store'u geri yazar | `tools/office_pairing.py:99-108` + `:149-160` | yayin silmeden once + ikinci yayin; anahtar silindigi icin indeksler uyusmaz | Kabul: fail-closed, R5 testli |
| T-7 kapi girdileri PR tarafindan yazilir | `scripts/ci_gate.py:35`, `ci_protected_paths.txt` | base/master'dan okunur; bu PR bu dosyalara dokunmuyor | Kabul: `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` beyanli, exposure artmiyor |

## B) Bulgular (ACIK / yeni)

### D-1 · DUSUK · `scripts/office_control_cors_test.py:49`
Senaryo: `make_server(0, TOK, {"run": mock_run})` `TDIR_ENV` yamalanmadan cagriliyor; `revoke_path` varsayilani artik `"auto"` oldugu icin `Pairing` gercek kullanici token dizinindeki `pairing.revoked` dosyasina `lstat` atiyor. Test, gelistirici makinesinin dosya sistemi durumuna bagli hale geliyor (izolasyon eksik). Yazma yok, `_check_revoked` cagrilmadigi icin rotasyon tetiklenmiyor → fonksiyonel flakiness beklenmiyor; `store="auto"` okumasi PR oncesinden beri var, bu PR yalniz bir `lstat` ekliyor. Cors testinin pairing oturum API'lerine (`redeem`/`issue`/`active`/`authorize`) hic dokunmadigi grep ile olculdu (exit 1 = eslesme yok).
Duzeltme: cors testinde `TDIR_ENV`'i gecici dizine yamala (veya `make_server(..., revoke_path=None, store=None)` test gecisi kullan). UNVERIFIED (kosulmadi).

### D-2 · DUSUK · `tools/office_pairing.py:88-90`
Senaryo: `an = max(time.time_ns(), onceki[0] + 2*10**9)` her yayinda mtime'i en az 2 sn ileri tasiyor; art arda N iptalde damga `now + 2N` saniyeye kayar. Karsilastirma yalniz esitlik oldugu icin islevsel etki yok, ancak damga dosyasi "gelecekte degismis" gorunur (yedek/senkron/OneDrive arac ve teshis kafa karisikligi).
Duzeltme: `min(onceki[0] + 2*10**9, time.time_ns() + 60*10**9)` gibi bir tavan koy ya da drift'i brief'te sinirla. UNVERIFIED (kosulmadi).

### D-3 · DUSUK · `superagent/04_docs_memory_context/qa_reports/D-245.json:12`
Senaryo: dosya yeni satir ile bitmiyor (`\ No newline at end of file`). Append-only QA/verify araclari bu dosyaya satir eklerse JSON bozulabilir; ayrica `report_sha256`/icerik karsilastirmalari satir sonu farkindan etkilenebilir.
Duzeltme: sonda `\n` birak. UNVERIFIED (kosulmadi).

Not (bulgu degil, dogrulama siniri): REPORT.md'deki self-test sayilari (23/23, 24/24, 62/62, 42/42, 26/26) ve "mutasyon" iddiasi bu incelemede KOSULMADI — test kosumu salt-okunur kuraliyla reddedildi. SHA256'lar ve satir sayilari dogrulandi; PASS yalniz CI kanitiyla ilan edilebilir (T6).

## Kapsam-disi mimari gozlemler (D-24x karar adayi)

- **G-1 (ORTA, D-246 adayi)** · `tools/office_control.py:281-285`: `pairing.sessions` ve `pairing.store_key` `with pairing.lock` altinda okunuyor ama `_check_revoked()` cagrilmiyor. Iptalden sonra bu yol eski `store_key` ile `store_index` hesaplayip `pilot_windows`'u filtreleyebilir; sonuc `409 approval_expired` (fail-closed), yetki yukseltmesi yok. Bosluk D-244'te de var; D-245 iptali varsayilan acik yaptigi icin rotasyonun tetiklenme sikligi artiyor — yeni sinif degil, exposure sinirli artis. Oneri: kilit altinda once `_check_revoked()` cagir.
- **G-2 (DUSUK, D-246 adayi)**: `revoke_all` es-zamanli iki cagrida iki gecici dosya + iki `os.replace` uretir; son yazan kazanir, iki servis de doner. Davranis dogru, test edilmemis.
- **G-3 (DUSUK, D-247 adayi)**: `load_store_key` anahtar okunamazsa yalniz `[WARN]` basip gecici kipe dusuyor (`tools/office_pairing.py:72-80`); fail-closed ama operator fark etmez, iptal/anahtar kaybi ile karisabilir.
- **G-4 (bilgi)**: `office_pairing.py` limiti 320→330 ve `test_pairing_store.py` 345→370 supersession olarak brief'te beyan edilmis; DECISION_LOG karar satiri kapanis commit'inde eklenecek (bu PR'da yok, beklenen).
- **G-5 (bilgi)**: squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi squash'in yapisal sonucudur; bulgu sayilmadi.

## C) Sonuc

YUKSEK: 0 ORTA: 0 DUSUK: 3

Incelenen tam SHA: `e67aaa1b1e8c9919f1cd8290c87b39839b5aab3b` (base `d-244-kalici-oturum-anahtari`).
Kapi atlatma, yetki yukseltme, gizli deger sizmasi, kullanici makinesinde istenmeyen kod ve kayit sahteciligi yolu BULUNMADI. Uc bulgu da DUSUK ve kozmetik/izolasyon sinifindadir; hicbiri merge'u bloklamaz. O-1, O-3, O-5, O-6, O-7, O-8 tam kapandi; O-2 kismen kapandi (D-1 kalan yuzey). D-244 merge edildikten sonra bu PR merge edilebilir; kosul: `verify` uc job (ubuntu, windows, gate) yesil + korunan yolda bagimsiz review kaydi (`qa_reports/D-245-review.json`, `yuksek=0`) + kullanici merge'i. Merge tavsiyesi: **EVET (kosullu)**.

## D) KANIT

komut: git rev-parse HEAD | exit: 0
komut: sed -n '1,60p' tools/test_pairing_store.py | exit: 0
komut: grep -n "def default_store\|def store_key_path\|def revoke_path\|def _stamp\|def _check_revoked\|def _save\|def _load" -A8 tools/office_pairing.py | exit: 0
komut: grep -n "class StoreKeyTests" -A22 tools/test_pairing_store.py | exit: 0
komut: python3 tools/test_pairing_store.py --self-test 2>&1 | tail -6 | exit: REDDEDILDI (salt-okunur kural; kosulmadi)
komut: diff scripts/office_verifier_d139.ps1 scripts/office_verifier_d245.ps1; echo "diff_exit=$?" | exit: 0
komut: grep -rn "TDIR_ENV\|make_server(" tools/test_office_pilot.py scripts/office_control_cors_test.py tools/office_control.py | head -20 | exit: 0
komut: grep -n "limits\|protected\|verifier\|allowlist" scripts/ci_gate.py | head -40 | exit: 0
komut: grep -n "TDIR_ENV\|environ\|make_server" scripts/office_control_cors_test.py | exit: 0
komut: tail -14 tools/test_pairing_store.py | exit: 0
komut: grep -rn "pairing.revoked\|revoke_path\|revoked" --include=*.py --include=*.ps1 --include=*.sh . | grep -v "test_pairing_store\|office_pairing.py" | head -20 | exit: 0
komut: wc -l tools/office_pairing.py tools/office_control.py tools/test_pairing_store.py scripts/ci_regression.txt scripts/office_verifier_d245.ps1 superagent/03_briefs/D-245_BRIEF.md superagent/03_briefs/D-245_REPORT.md | exit: 0
komut: grep -n "redeem\|issue\|active\|authorize\|Pairing" scripts/office_control_cors_test.py | exit: 1
komut: sed -n '600,630p' tools/test_office_pilot.py | exit: 0
komut: sed -n '40,100p' scripts/office_control_cors_test.py | exit: 0
komut: sed -n '270,295p' tools/office_control.py | exit: 0
komut: grep -c "    def test_" tools/test_pairing_store.py | exit: 0
komut: grep -n "_save(" tools/office_pairing.py | exit: 0
komut: sha256sum tools/office_pairing.py tools/office_control.py tools/test_pairing_store.py scripts/ci_regression.txt scripts/office_verifier_d245.ps1 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
