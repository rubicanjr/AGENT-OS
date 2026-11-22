$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vp = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-129-verify.jsonl'
$al = Get-Content 'superagent\03_briefs\D-129_allowlist.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$checks = New-Object System.Collections.ArrayList
function AddChk($n,$e,$a,$ok){ [void]$checks.Add([pscustomobject]@{name=$n;expected=$e;actual=$a;pass=[bool]$ok}) }

# 1) Limitler: D-129_allowlist.json'dan ELLE degil, JSON'dan okunur.
foreach($p in $al.limits.PSObject.Properties){
  $f = $p.Name; $lim = [int]$p.Value
  if(Test-Path -LiteralPath $f){
    $n = (Get-Content -LiteralPath $f -Encoding UTF8).Count
    AddChk ("line:" + $f) ("<=" + $lim) "$n" ($n -le $lim)
  } else {
    AddChk ("line:" + $f) ("<=" + $lim) "MISSING" $false
  }
}

# 2) frozen_src_m = 0: git status ' M' satirlari YALNIZ unfrozen + runtime jsonl olabilir.
$unfrozen = @($al.unfrozen)
$m = @(git status --short | Where-Object { $_ -match '^ M|^M ' } | Where-Object {
  $line = $_.Substring(3).Trim()
  $inUnfrozen = ($unfrozen -contains $line)
  $isRuntime = ($line -match 'office_events\.jsonl$') -or ($line -match 'verify\.jsonl$')
  -not ($inUnfrozen -or $isRuntime)
})
AddChk 'frozen_src_m' '0' "$($m.Count)" ($m.Count -eq 0)

# 3) Journal SHA256 testlerden ONCE.
$journal = Join-Path $root 'office_events.jsonl'
$shaBefore = if(Test-Path -LiteralPath $journal){ (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash } else { 'NOFILE' }

# 4) cors_test (H18-H23).
python scripts/office_control_cors_test.py | Out-Null
AddChk 'cors_H18_H23' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)

# 5) Modul self-test'leri: 5 modul + regresyon seti (JSON tests'ten; ozel adlar haric).
$special = @('cors_H18_H23', 'journal_sha_unchanged')
foreach($t in @($al.tests)){
  if($special -contains $t){ continue }
  $mod = "tools\" + $t + ".py"
  if(Test-Path -LiteralPath $mod){
    python $mod --self-test | Out-Null
    AddChk ("selftest:" + $t) 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
  } else {
    AddChk ("selftest:" + $t) 'exit0' "MISSING" $false
  }
}

# 6) Journal SHA256 testlerden SONRA; ONCE ile AYNI olmali.
$shaAfter = if(Test-Path -LiteralPath $journal){ (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash } else { 'NOFILE' }
AddChk 'journal_sha_unchanged' 'same' "$shaBefore=$shaAfter" ($shaBefore -eq $shaAfter)

# 7) Hepsi PASS ise tek satir verify kaydi (D-135 semasi, builder_actor='kilo-code').
$all = $true
foreach($c in $checks){ if(-not $c.pass){ $all = $false } }
$need = $true
if(Test-Path -LiteralPath $vp){
  foreach($ln in (Get-Content -LiteralPath $vp -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })){
    $o = $ln | ConvertFrom-Json
    if($o.decision_id -eq 'D-129' -and $o.verdict -eq 'PASS'){ $need = $false }
  }
}
if($need -and $all){
  $rec = [ordered]@{decision_id='D-129';verdict='PASS';frozen_violations=0;builder_actor='kilo-code';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vp, ($rec | ConvertTo-Json -Depth 6 -Compress) + "`n", [System.Text.UTF8Encoding]::new($false))
  Write-Host 'VERIFY PASS appended'
} elseif(-not $all){
  Write-Host 'MEASUREMENTS FAILED'
  $checks | Where-Object { -not $_.pass } | ForEach-Object { Write-Host ("FAIL: " + $_.name + " expected=" + $_.expected + " actual=" + $_.actual) }
} else {
  Write-Host 'PASS record present'
}

# 8) Gate.
python tools/role_gate.py --check D-129 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"
