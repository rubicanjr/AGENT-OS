# VERIFIER office automation - D-125 (role: VERIFIER). NEVER commits/edits source.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$viewerRoot = "C:\Users\rubic\OneDrive\Masaüstü\RUBI OS\QWENPROJELER\AGENT OS OFFICE 3D"
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-125-verify.jsonl'

$checks = New-Object System.Collections.ArrayList
function AddChk($name,$expected,$actual,$ok){ [void]$checks.Add([pscustomobject]@{name=$name;expected=$expected;actual=$actual;pass=[bool]$ok}) }

# 1. Self-test & Limits
python tools/office_control.py --self-test | Out-Null; AddChk 'control_selftest' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
$n1=(Get-Content tools\office_control.py -Encoding UTF8).Count; AddChk 'line_control' '<=260' "$n1" ($n1 -le 260)
$n2=(Get-Content "$viewerRoot\office3d_console.js" -Encoding UTF8).Count; AddChk 'line_consolejs' '<=200' "$n2" ($n2 -le 200)
$n3=(Get-Content superagent\00_charter\OFFICE_CONTROL.md -Encoding UTF8).Count; AddChk 'line_controlmd' '<=60' "$n3" ($n3 -le 60)

# 2. QA & Frozen
$qaOk=$false; try { Get-Content "$viewerRoot\D-125.json" -Raw -Encoding UTF8 | ConvertFrom-Json | Out-Null; $qaOk=$true } catch {}
AddChk 'qa_json_valid' 'parses' "ok=$qaOk" $qaOk
$m=(git status --short | Select-String -Pattern '^ M|^M ' | Where-Object { $_.Line -notmatch 'office_events\.jsonl' -and $_.Line -notmatch 'verify\.jsonl' }).Count
AddChk 'frozen_src_m' '0' "$m" ($m -eq 0)

# 3. Regression
$reg=@('office_stream','office_dispatch','office_bridge','office_view','role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')
$regOk=$true; foreach($r in $reg){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$regOk=$false} }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk

# 4. Write Record
$allOk=$true; foreach($c in $checks){ if(-not $c.pass){$allOk=$false} }
$needWrite=$true
if (Test-Path $vpath) { foreach($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})) { $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-125' -and $o.verdict -eq 'PASS' -and $o.frozen_violations -eq 0){$needWrite=$false} } }

if ($needWrite -and $allOk) {
  $rec=[ordered]@{decision_id='D-125';verdict='PASS';frozen_violations=0;builder_actor='claude-builder';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vpath, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host '✅ D-125 verify record appended (BOM-free)'
} elseif (-not $allOk) { Write-Host '❌ MEASUREMENTS FAILED' } else { Write-Host '✅ Valid PASS record present' }

Write-Host '--- gate check ---'
python tools/role_gate.py --check D-125 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"
