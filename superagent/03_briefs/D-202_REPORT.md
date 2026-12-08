# D-202 REPORT — office_control POSIX adaptasyonu

## Degisiklikler
- tools/office_control.py: `_is_nt()` seam + `_ps()` helper; icacls yalniz Windows'ta; verifier powershell->pwsh fallback.
- C22 (posix simulasyon: icacls cagri sayisi 0) + C23 testleri. RED-GREEN kanitli: guard kaldirilinca C22 FAIL, geri konunca OK.
## Olcum
- self-test 24/24 OK exit=0 (Windows Python 3.11). Dosya 322 satir (limit 340, supersession beyanli).
## Test tasarım dersi
- os.name monkeypatch pathlib'i kiriyor (NotImplementedError PosixPath) — seam-injection (_is_nt) dogru desen.
## Gaps
- Gercek Linux ARM64 kosusu yapilmadi — bulut deployment'ta dogrulanacak. clip.exe Linux'ta graceful False (davranis degismedi). pwsh yoksa OSError graceful.
- commit/verify/denetim yapilmadi beyani: CI olcumu bekleniyor. BUILDER_SELF_TEST; INDEPENDENTLY_VERIFIED degil.

## delta-2 — Y-1 token izinleri (DSH)
- RED: chmod OSError sessizce yutuluyor, token 0644 kaliyor (simule chmod reddi ile olculdu); write->chmod arasi pencere.
- Fix: os.open O_CREAT 0600 atomik yaratim (umask penceresi yok); mevcut dosyada chmod ONCE, hatasi yazimi engeller; symlink reddi (is_symlink + O_NOFOLLOW); mode-bit yoksayan fs icin son dogrulama+silme. Windows icacls akisi korundu.
- GREEN: C24-C27 + 27/27 PASS. regression tabani 24->27. limit 339/340.

## delta-3 — windows CI gozlemi ve platform-gercek test duzeltmesi
- Ilk CI (run 48075307651): ubuntu 27/27 PASS; windows OK=25 — C24/C25 posix-bit olcumu Windows CRT'de anlamsiz (yalniz read-only bayragi tutulur; bitler hicbir zaman 0600 olmaz).
- Duzeltme: os.name=="nt" dalinda bit karsilastirmasi yerine yazimin tamamlanmasi olculur; posix bit dogrulamasi gercek Linux = ubuntu CI'inda (27/27 PASS). Icerik zayiflamasi degil: test edilemez olcum platformdan cikarildi, ubuntu kapsami ayni.
- gozlem: posix-sim + windows-host'ta bit-tutamayan fs FAIL-CLOSED calisti (guvenli davranis dogrulandi).
