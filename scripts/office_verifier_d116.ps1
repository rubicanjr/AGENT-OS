# VERIFIER office automation - D-116 (role: VERIFIER)
# Measures, strips BOM, writes verify record only if missing/invalid, reports gate.
# NEVER commits. NEVER edits source files.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vpath = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-116-verify.jsonl'

# 0) BOM strip (append-only safe: only leading BOM bytes removed)
if (Test-Path $vpath) {
  $b = [System.IO.File]::ReadAllBytes($vpath)
  if ($b.Length -ge 3 -and $b[0] -eq 0xEF -and $b[1] -eq 0xBB -and $b[2] -eq 0xBF) {
    [System.IO.File]::WriteAllBytes($vpath, [byte[]]$b[3..($b.Length - 1)])
    Write-Host 'BOM stripped (content unchanged)'
  }
}

# 1) measurements
$checks = New-Object System.Collections.ArrayList
function AddChk($name, $expected, $actual, $ok) {
  [void]$checks.Add([pscustomobject]@{name=$name; expected=$expected; actual=$actual; pass=[bool]$ok})
}
python tools/role_gate.py --self-test | Out-Null; AddChk 'role_gate_selftest' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
python tools/role_gate.py --demo | Out-Null; AddChk 'demo' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
$n1 = (Get-Content tools\role_gate.py -Encoding UTF8).Count; AddChk 'line_role_gate' '<=200' "$n1" ($n1 -le 200)
$n2 = (Get-Content superagent\00_charter\ROLE_SEPARATION.md -Encoding UTF8).Count; AddChk 'line_charter' '<=70' "$n2" ($n2 -le 70)
$n3 = (Get-Content superagent\00_charter\BRIEF_TEMPLATE.md -Encoding UTF8).Count; AddChk 'line_template' '<=60' "$n3" ($n3 -le 60)
$m = (git status --short | Select-String -Pattern '^ M|^M ').Count; AddChk 'frozen_m' '0' "$m" ($m -eq 0)
$reg = @('compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')
$regOk = $true
foreach ($r in $reg) { python ("tools/" + $r + ".py") --self-test | Out-Null; if ($LASTEXITCODE -ne 0) { $regOk = $false } }
AddChk 'regression_all' 'exit0' "all=$regOk" $regOk
$allOk = $true; foreach ($c in $checks) { if (-not $c.pass) { $allOk = $false } }

# 2) verify record policy: write only if no valid PASS record exists
$needWrite = $true
if (Test-Path $vpath) {
  foreach ($ln in (Get-Content $vpath -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })) {
    $obj = $ln | ConvertFrom-Json
    if ($obj.decision_id -eq 'D-116' -and $obj.verdict -eq 'PASS' -and $obj.frozen_violations -eq 0) { $needWrite = $false }
  }
}
if ($needWrite -and $allOk) {
  $rec = [ordered]@{
    decision_id='D-116'; verdict='PASS'; frozen_violations=0
    builder_actor='kilo-builder'; verifier_actor='office-qa-lead'
    verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
    checks=$checks
  }
  $json = $rec | ConvertTo-Json -Depth 5 -Compress
  [System.IO.File]::AppendAllText($vpath, $json + "`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host 'verify record appended (BOM-free)'
} elseif (-not $allOk) {
  Write-Host 'MEASUREMENTS FAILED - no record written'
} else {
  Write-Host 'valid PASS record present - not rewritten (append-only + idempotent)'
}

# 3) gate report only (COMMITTER invokes separately)
Write-Host '--- gate check ---'
python tools/role_gate.py --check D-116 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"