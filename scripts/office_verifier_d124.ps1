# VERIFIER office automation - D-124 (role: VERIFIER). NEVER commits/edits source.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$viewerRoot = "C:\Users\rubic\OneDrive\Masaüstü\RUBI OS\QWENPROJELER\AGENT OS OFFICE 3D"
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-124-verify.jsonl'

$checks = New-Object System.Collections.ArrayList
function AddChk($name,$expected,$actual,$ok){ [void]$checks.Add([pscustomobject]@{name=$name;expected=$expected;actual=$actual;pass=[bool]$ok}) }

# 1. Dosya Satır Sayıları
$n1=(Get-Content "$viewerRoot\office3d.js" -Encoding UTF8).Count; AddChk 'line_office3d' '<=300' "$n1" ($n1 -le 300)
$n2=(Get-Content "$viewerRoot\office3d_console.js" -Encoding UTF8).Count; AddChk 'line_console' '<=210' "$n2" ($n2 -le 210)
$n3=(Get-Content "$viewerRoot\office3d_anim.js" -Encoding UTF8).Count; AddChk 'line_anim' '<=160' "$n3" ($n3 -le 160)
$n4=(Get-Content "$viewerRoot\office3d_assets.js" -Encoding UTF8).Count; AddChk 'line_assets' '<=220' "$n4" ($n4 -le 220)

# 2. QA JSON
$qaOk=$false; try { Get-Content "$viewerRoot\D-124.json" -Raw -Encoding UTF8 | ConvertFrom-Json | Out-Null; $qaOk=$true } catch {}
AddChk 'qa_json_valid' 'parses' "ok=$qaOk" $qaOk

# 3. Frozen Modüller
$m=(git status --short | Select-String -Pattern '^ M|^M ' | Where-Object { $_.Line -notmatch 'office_events\.jsonl' -and $_.Line -notmatch 'verify\.jsonl' -and $_.Line -notmatch 'D-124' }).Count
AddChk 'frozen_src_m' '0' "$m" ($m -eq 0)

# 4. Self-Test (Python)
python tools/office_bridge.py --self-test | Out-Null; AddChk 'bridge_selftest' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
python tools/office_control.py --self-test | Out-Null; AddChk 'control_selftest' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)

# 5. Node --check (eğer node varsa)
$nodeOk=$true
if (Get-Command node -ErrorAction SilentlyContinue) {
  foreach ($f in @('office3d.js','office3d_console.js','office3d_anim.js','office3d_assets.js')) {
    node --check "$viewerRoot\$f" 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { $nodeOk=$false }
  }
  AddChk 'node_check' 'exit0 x4' "all=$nodeOk" $nodeOk
} else {
  AddChk 'node_check' 'skipped' 'node yok' $true
}

# 6. Regression
$reg=@('office_stream','office_dispatch','office_view','role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')
$regOk=$true; foreach($r in $reg){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$regOk=$false} }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk

# 7. Write Record
$allOk=$true; foreach($c in $checks){ if(-not $c.pass){$allOk=$false} }
$needWrite=$true
if (Test-Path $vpath) { foreach($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})) { $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-124' -and $o.verdict -eq 'PASS' -and $o.frozen_violations -eq 0){$needWrite=$false} } }

if ($needWrite -and $allOk) {
  $rec=[ordered]@{decision_id='D-124';verdict='PASS';frozen_violations=0;builder_actor='claude-cowork';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vpath, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host '✅ D-124 verify record appended (BOM-free)'
} elseif (-not $allOk) { Write-Host '❌ MEASUREMENTS FAILED' } else { Write-Host '✅ Valid PASS record present' }

Write-Host '--- gate check ---'
python tools/role_gate.py --check D-124 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"