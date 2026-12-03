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
