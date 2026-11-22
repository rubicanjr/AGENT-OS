# VERIFIER D-135 (role: VERIFIER). NEVER commits/edits source.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$viewerRoot = Join-Path $root 'office3d'
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-135-verify.jsonl'

# Allowlist JSON'dan oku (D-134 dersi: elle regex YOK)
$allowlist = Get-Content 'superagent\03_briefs\D-135_allowlist.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$unfreeze = $allowlist.unfrozen
$limits = $allowlist.limits
$frozen = $allowlist.frozen

$checks = New-Object System.Collections.ArrayList
function AddChk($name,$expected,$actual,$ok){ [void]$checks.Add([pscustomobject]@{name=$name;expected=$expected;actual=$actual;pass=[bool]$ok}) }

# 1. Limitler (allowlist'ten)
$n1=(Get-Content "$viewerRoot\office3d_console.js" -Encoding UTF8).Count
AddChk 'line_console' "<=$($limits.'office3d/office3d_console.js')" "$n1" ($n1 -le $limits.'office3d/office3d_console.js')
$n2=(Get-Content "tools\office_control.py" -Encoding UTF8).Count
AddChk 'line_control' "<=$($limits.'tools/office_control.py')" "$n2" ($n2 -le $limits.'tools/office_control.py')

# 2. CORS yapısı (tek-kaynak ACAO)
$sendAcao = (Select-String -Path "tools\office_control.py" -Pattern 'Access-Control-Allow-Origin' -Context 0,2).Count
$doOptionsAcao = (Select-String -Path "tools\office_control.py" -Pattern 'do_OPTIONS' -Context 0,10 | Select-String -Pattern 'Access-Control-Allow-Origin').Count
AddChk 'single_acao_source' '1 (only _send)' "$sendAcao/$doOptionsAcao" (($sendAcao -eq 1) -and ($doOptionsAcao -eq 0))

# 3. do_OPTIONS var mı
$hasDoOptions = (Select-String -Path "tools\office_control.py" -Pattern 'def do_OPTIONS' -Quiet)
AddChk 'do_OPTIONS_present' 'true' "$hasDoOptions" $hasDoOptions

# 4. Frozen modüller (allowlist'ten)
$frozenPattern = '^ M|^M '
$excludePattern = ($unfreeze -join '|') -replace '\.', '\.' -replace '/', '/'
$m=(git status --short | Select-String -Pattern $frozenPattern | Where-Object { $_.Line -notmatch $excludePattern -and $_.Line -notmatch 'office_events\.jsonl' -and $_.Line -notmatch 'verify\.jsonl' -and $_.Line -notmatch 'D-135' -and $_.Line -notmatch 'D-135_REPORT' }).Count
AddChk 'frozen_src_m' '0' "$m" ($m -eq 0)

# 5. CORS testi H18-H23
python scripts/office_control_cors_test.py | Out-Null
AddChk 'cors_test_H18-H23' '7/7 exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)

# 6. Self-test (16/16)
python tools/office_control.py --self-test | Out-Null
AddChk 'control_selftest' '16/16 exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)

# 7. Node --check
$nodeOk=$true
if (Get-Command node -ErrorAction SilentlyContinue) {
  foreach ($f in @('office3d.js','office3d_console.js','office3d_anim.js','office3d_assets.js')) {
    node --check "$viewerRoot\$f" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { $nodeOk=$false }
  }
  AddChk 'node_check' 'exit0 x4' "all=$nodeOk" $nodeOk
} else { AddChk 'node_check' 'skipped' 'node yok' $true }

# 8. Regresyon
$reg=@('office_stream','office_dispatch','office_view','role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')
$regOk=$true; foreach($r in $reg){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$regOk=$false} }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk

# 9. Write Record
$allOk=$true; foreach($c in $checks){ if(-not $c.pass){$allOk=$false} }
$needWrite=$true
if (Test-Path $vpath) { foreach($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})) { $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-135' -and $o.verdict -eq 'PASS' -and $o.frozen_violations -eq 0){$needWrite=$false} } }

if ($needWrite -and $allOk) {
  $rec=[ordered]@{decision_id='D-135';verdict='PASS';frozen_violations=0;builder_actor='kilo-code';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vpath, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host '✅ D-135 verify record appended'
} elseif (-not $allOk) { Write-Host '❌ MEASUREMENTS FAILED' } else { Write-Host '✅ Valid PASS record present' }

Write-Host '--- gate check ---'
python tools/role_gate.py --check D-135 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"