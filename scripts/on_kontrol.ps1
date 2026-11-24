Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# D-167 A1 sarmalayicisi (PS 5.1, SALT OKUR): `git commit` SONRASI, `git push` ONCESI kosulur.
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\on_kontrol.ps1 D-NNN [--base origin/master] [--head HEAD] [--branch <dal>]
# Hukum scripts\review_precheck.py'nindir (o da scripts\ci_gate.py --event local kosar). Ag YOK: once `git fetch` kosun.
# Exit: 0 = PRECHECK PASS, 1 = PRECHECK FAIL, 2 = girdi/ortam hatasi (PASS DEGIL). python kosulamazsa exit 2.
$ErrorActionPreference = 'Stop'
$rc = 2
try { python scripts\review_precheck.py @args; $rc = $LASTEXITCODE } catch { Write-Host ('[GIRDI] python kosulamadi: ' + $_.Exception.Message); Write-Host 'PRECHECK FAIL'; $rc = 2 }
if($null -eq $rc){ $rc = 2 }
Write-Host ('exit=' + $rc)
exit $rc
