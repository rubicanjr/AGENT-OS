# VERIFIER D-134 (role: VERIFIER). NEVER commits/edits source.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$viewerRoot = Join-Path $root 'office3d'
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-134-verify.jsonl'

$checks = New-Object System.Collections.ArrayList
function AddChk($name,$expected,$actual,$ok){ [void]$checks.Add([pscustomobject]@{name=$name;expected=$expected;actual=$actual;pass=[bool]$ok}) }

# 1. Satır limitleri
$n1=(Get-Content "$viewerRoot\office3d_console.js" -Encoding UTF8).Count; AddChk 'line_console' '<=210' "$n1" ($n1 -le 210)
$n2=(Get-Content "tools\office_control.py" -Encoding UTF8).Count; AddChk 'line_control' '<=260' "$n2" ($n2 -le 260)

# 2. Token dosyası REPO DIŞINDA (C16)
$tokFile = Join-Path $env:LOCALAPPDATA 'agent_os\control.token'
AddChk 'token_outside_repo' 'LOCALAPPDATA' $tokFile (Test-Path $tokFile)
$tokInRepo = Test-Path (Join-Path $root 'control.token')
AddChk 'token_not_in_repo' 'false' "$tokInRepo" (-not $tokInRepo)

# 3. --show-token komutu var mı
$hasShow = (Select-String -Path "tools\office_control.py" -Pattern 'show-token' -Quiet)
AddChk 'show_token_cmd' 'present' "$hasShow" $hasShow

# 4. Frozen modüller (izinli: .gitignore, office_control.py, office_events.jsonl)
$frozenPattern = '^ M|^M '
$excludePattern = 'office_events\.jsonl|verify\.jsonl|D-134|D-134_REPORT|\.gitignore|tools/office_control\.py|office_verifier_d124|office_verifier_d125'
$m=(git status --short | Select-String -Pattern $frozenPattern | Where-Object { $_.Line -notmatch $excludePattern }).Count
AddChk 'frozen_src_m' '0' "$m" ($m -eq 0)

# 5. Self-test (16/16)
python tools/office_control.py --self-test | Out-Null; AddChk 'control_selftest' '16/16 exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)

# 6. Node --check
$nodeOk=$true
if (Get-Command node -ErrorAction SilentlyContinue) {
  foreach ($f in @('office3d.js','office3d_console.js','office3d_anim.js','office3d_assets.js')) {
    node --check "$viewerRoot\$f" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { $nodeOk=$false }
  }
  AddChk 'node_check' 'exit0 x4' "all=$nodeOk" $nodeOk
} else { AddChk 'node_check' 'skipped' 'node yok' $true }

# 7. Regresyon
$reg=@('office_stream','office_dispatch','office_view','role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')
$regOk=$true; foreach($r in $reg){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$regOk=$false} }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk

# 8. Write Record
$allOk=$true; foreach($c in $checks){ if(-not $c.pass){$allOk=$false} }
$needWrite=$true
if (Test-Path $vpath) { foreach($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})) { $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-134' -and $o.verdict -eq 'PASS' -and $o.frozen_violations -eq 0){$needWrite=$false} } }

if ($needWrite -and $allOk) {
  $rec=[ordered]@{decision_id='D-134';verdict='PASS';frozen_violations=0;builder_actor='kilo-code';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vpath, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host '✅ D-134 verify record appended'
} elseif (-not $allOk) { Write-Host '❌ MEASUREMENTS FAILED' } else { Write-Host '✅ Valid PASS record present' }

Write-Host '--- gate check ---'
python tools/role_gate.py --check D-134 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"
