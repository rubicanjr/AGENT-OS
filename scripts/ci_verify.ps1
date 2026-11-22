# D-139 CI_VERIFIER (windows-latest, Windows PowerShell 5.1). Paket kurulumu YOK, secret YOK.
# 1) scripts/*.ps1 parse  2) python self-test + CORS + journal SHA  3) E2 testi  4) PR kararinin verifier'i -DryRun.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$script:fail = 0
function Chk($n, $ok){ if($ok){ Write-Host ('[OK]   ' + $n) } else { Write-Host ('[FAIL] ' + $n); $script:fail = 1 } }
Write-Host ('PSVersion=' + $PSVersionTable.PSVersion.ToString())
Chk 'Windows PowerShell 5.x' ($PSVersionTable.PSVersion.Major -eq 5)

$ps1 = @(Get-ChildItem -LiteralPath (Join-Path $root 'scripts') -Filter '*.ps1' | Sort-Object Name)
foreach($f in $ps1){
  $tok = $null; $err = $null
  [void][System.Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$tok, [ref]$err)
  Chk ('parse:' + $f.Name) (@($err).Count -eq 0)
  foreach($e in @($err)){ Write-Host ('  satir ' + $e.Extent.StartLineNumber + ': ' + $e.Message) }
}
Chk ('parse dosya sayisi >=16 (olculen=' + $ps1.Count + ')') ($ps1.Count -ge 16)

$journal = Join-Path $root 'office_events.jsonl'
$before = (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash
foreach($m in @(Get-Content -LiteralPath (Join-Path $root 'scripts\ci_regression.txt') -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })){
  $m = $m.Trim()
  if($m -notmatch '^[a-z0-9_]+$'){ Chk ('selftest:' + $m + ' gecersiz modul adi') $false; continue }
  python ('tools\' + $m + '.py') --self-test | Out-Null
  Chk ('selftest:' + $m) ($LASTEXITCODE -eq 0)
}
python scripts\office_control_cors_test.py | Out-Null
Chk 'cors_H18_H23' ($LASTEXITCODE -eq 0)
$after = (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash
Chk ('journal_sha_unchanged (' + $before + ')') ($before -eq $after)

& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\office_verifier_e2_test.ps1')
Chk 'E2 testi (FAIL kaydi eklenir, DryRun yazmaz)' ($LASTEXITCODE -eq 0)

# Karar kapisi (yalniz pull_request): kod degistiren PR, karar ID'li dal + allowlist + -DryRun destekli verifier ister.
if($env:CI_EVENT -eq 'pull_request'){
  $changed = @(git diff --name-only origin/master...HEAD | Where-Object { $_ -ne '' })
  Chk 'degisen dosyalar olculdu (git diff exit 0)' ($LASTEXITCODE -eq 0)
  $num = ''; if($env:CI_HEAD_REF -match '^d-([0-9]{3})-[a-z0-9-]+$'){ $num = $Matches[1] }
  $alf = Join-Path $root ('superagent\03_briefs\D-' + $num + '_allowlist.json')
  $vs = Join-Path $root ('scripts\office_verifier_d' + $num + '.ps1')
  if($num -ne '' -and (Test-Path -LiteralPath $alf) -and (Test-Path -LiteralPath $vs)){
    $closed = @(git show origin/master:superagent/00_charter/DECISION_LOG.md | Where-Object { $_.Contains('| **D-' + $num + '** |') })
    Chk ('D-' + $num + ' master DECISION_LOG''da kayitli DEGIL (kapanmis karar yeniden kullanilamaz)') ($LASTEXITCODE -eq 0 -and $closed.Count -eq 0)
    $dr = ((Get-Content -LiteralPath $vs -Raw) -match '\[switch\]\$DryRun')
    Chk ('verifier -DryRun destekliyor: office_verifier_d' + $num + '.ps1') $dr
    if($dr){
      & powershell -NoProfile -ExecutionPolicy Bypass -File $vs -DryRun -BaseRef origin/master
      Chk ('dryrun:D-' + $num) ($LASTEXITCODE -eq 0)
    }
  } else {
    $kod = @($changed | Where-Object { $_ -notmatch '\.md$' })
    foreach($k in $kod){ Write-Host ('  allowlist''siz kod/veri degisikligi: ' + $k) }
    Chk ('karar allowlist''i + verifier yok -> yalniz *.md degisebilir (docs-only); ihlal=' + $kod.Count) ($kod.Count -eq 0)
  }
} else { Write-Host ('[SKIP] karar kapisi: olay pull_request degil (' + $env:CI_EVENT + ')') }

$dirty = @(git status --porcelain).Count
Chk ('calisma agaci temiz (git status satir=' + $dirty + ')') ($dirty -eq 0)
if($script:fail -ne 0){ Write-Host 'CI_VERIFY FAIL'; exit 1 }
Write-Host 'CI_VERIFY PASS'
exit 0
