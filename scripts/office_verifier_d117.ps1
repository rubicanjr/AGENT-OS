# VERIFIER office automation - D-117 (role: VERIFIER). NEVER commits/edits source.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-117-verify.jsonl'
if (Test-Path $vpath) {
  $b = [System.IO.File]::ReadAllBytes($vpath)
  if ($b.Length -ge 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB -and $b[2] -eq 0xBF) {
    [System.IO.File]::WriteAllBytes($vpath, [byte[]]$b[3..($b.Length - 1)])
    Write-Host 'BOM stripped (content unchanged)'
  }
}
$checks = New-Object System.Collections.ArrayList
function AddChk($name,$expected,$actual,$ok){ [void]$checks.Add([pscustomobject]@{name=$name;expected=$expected;actual=$actual;pass=[bool]$ok}) }
python tools/office_stream.py --self-test | Out-Null; AddChk 'stream_selftest' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
python tools/office_stream.py --demo | Out-Null; AddChk 'stream_demo' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
python tools/office_stream.py --show | Out-Null; AddChk 'stream_show' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
$n1=(Get-Content tools\office_stream.py -Encoding UTF8).Count; AddChk 'line_stream' '<=240' "$n1" ($n1 -le 240)
$n2=(Get-Content superagent\00_charter\OFFICE_EVENT_CONTRACT.md -Encoding UTF8).Count; AddChk 'line_contract' '<=80' "$n2" ($n2 -le 80)
$qaOk=$false; try { Get-Content (Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-117.json') -Raw -Encoding UTF8 | ConvertFrom-Json | Out-Null; $qaOk=$true } catch {}
AddChk 'qa_json_valid' 'parses' "ok=$qaOk" $qaOk
$m=(git status --short | Select-String -Pattern '^ M|^M ').Count; AddChk 'frozen_m' '0' "$m" ($m -eq 0)
$reg=@('role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet'); $regOk=$true
foreach($r in $reg){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$regOk=$false} }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk
$noRootEvents = -not (Test-Path (Join-Path $root 'office_events.jsonl')); AddChk 'events_not_in_root' 'true' "$noRootEvents" $noRootEvents
$allOk=$true; foreach($c in $checks){ if(-not $c.pass){$allOk=$false} }
$needWrite=$true
if (Test-Path $vpath) { foreach($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})) { $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-117' -and $o.verdict -eq 'PASS' -and $o.frozen_violations -eq 0){$needWrite=$false} } }
if ($needWrite -and $allOk) {
  $rec=[ordered]@{decision_id='D-117';verdict='PASS';frozen_violations=0;builder_actor='kilo-builder';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vpath, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host 'verify record appended (BOM-free)'
} elseif (-not $allOk) { Write-Host 'MEASUREMENTS FAILED - no record written' } else { Write-Host 'valid PASS record present - not rewritten' }
Write-Host '--- gate check ---'
python tools/role_gate.py --check D-117 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"