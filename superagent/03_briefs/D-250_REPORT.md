# D-250 RAPOR — pilot okuma yolu Windows zaman aşımı düzeltmesi

## Gerçek Durum (kanıta bağlı)

Teslim edilen: `win_acl_verify_many` (tek PowerShell'de toplu ACL doğrulama, yollar stdin JSON), `receipts()` Windows dalında scan başına en çok 1 doğrulama süreci, konsol okuma zaman aşımı 3500→10000 ms. Commit/verify/denetim YAPILMADI (COMMITTER kullanıcı).

## Kök neden ölçümü (2026-12-24, kullanıcı makinesi FINANSKODU, Windows 11, Python 3.11)
- `pilot.lookup("GEN-01")`: 2,60/2,71/2,71 sn · `journal_id` 0,002 sn · `lock_file` 0,000 sn · **`receipts(jid)` 2,56 sn** (maliyetin tamamı)
- Tek `_win_acl_verify` (1 PowerShell): 0,36–0,40 sn; scan'de ~6+ yol × 0,4 sn ≈ 2,6 sn
- Konsol `refreshPilot` zaman aşımı 3500 ms → servis yanıtı yetişemiyor, "Güncel kayıt okunamadı"
- Toplu doğrulama prototipi aynı makinede: 3 yol tek süreçte 0,34–0,45 sn → tasarım varsayımı doğrulandı

## Uygulama sonrası doğrulama (aynı makine, gerçek ACL)
`win_acl_verify_many` doğrudan koşuldu: korunan dizin owner=True→True (0,56 sn) · owner=False→True · normal dizin owner=True→False · karışık liste→False · boş liste→True (süreçsiz) · varolmayan yol→False. Tekli `_win_acl_verify` ile eşdeğer (pozitif+negatif).

## Self-test sayımları (VM, Linux)
- `test_pilot_genel`: 42/42 [OK] (R11: tek süreç/stdin/fail-closed; R12: scan başına 1 çağrı + küme eşitliği + owner=True + red fail-closed; R13: windows CI'da gerçek eşdeğerlik)
- `test_office_pilot`: 42/42 · `office_control` self-test: 62/62 — Linux davranışı değişmedi
- ci_verify.sh tam kapı: sonuçlar PR yorumunda / CI run URL raporun sonunda

## Windows CI kanıtı
- windows job run URL: https://github.com/rubicanjr/AGENT-OS/actions/runs/51532029294/job/159260392552 — logda `test_r13_gercek_esdegerlik ... ok` ve `test_r12_receipts_toplu ... ok` (07:03Z, commit 4d26a3d; sonraki kapanis commiti yalniz artefakt), `Ran 42 tests ... [OK] selftest:test_pilot_genel exit=0 OK=42`
- `[CAPABILITY_GAP: win_acl_olcum_ci]`: CI makinesi kullanıcı makinesi değil; nihai maliyet kanıtı canlı kabulde (GEN-01 sonucu ekranda)

## Satir/SHA256
- tools/office_control.py 735 · tools/office_pilot.py 743 · office3d/office3d_console.js 583 · tools/test_pilot_genel.py 570 (limit 580) · scripts/ci_regression.txt 29

## Limit beyanı (supersession)
`test_pilot_genel.py` limiti 560→580: ilk taslak R11-R13'ü karşılamadı (509→569); test içeriği kısılmadı, limit beyanla artırıldı.

## TRAP raporu
T5 pay: control 735/760, pilot 743/750, console 583/590, test 569/580. T4: Windows ölçümleri kullanıcı makinesinden, aksi etiketli. T6: verify artefaktı yazılmadı.

## Açık gap'ler
- `[CAPABILITY_GAP: win_acl_olcum_ci]` (yukarıda). Ön inceleme D-1..D-4 ve final D-250-2 (docstring genişliği) bloklayıcı değil; final merge koşulları rapor sonunda.

## Final review koşul kapanışları
- (1) windows run URL + R13 PASS: KAPANDI (yukarıdaki URL, 4d26a3d windows job)
- (2) D-250-1 brief düzeltmesi: yapıldı (madde 1 stdin)
- (3) D-250-3 supersession beyanı: DECISION_LOG D-250 satırında
