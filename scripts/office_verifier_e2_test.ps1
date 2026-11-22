# D-139 errata E2 testi: PASS kaydi varken olcum FAIL olursa FAIL kaydi EKLENIR; -DryRun hic yazmaz; frozen ihlali FAIL verir.
# Gercek verify.jsonl'a YAZMAZ: repo icinde gecici dizin (-TestDir), sonunda silinir.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$td = Join-Path $root ('_e2_tmp_' + [guid]::NewGuid().ToString('N').Substring(0, 8))
[void](New-Item -ItemType Directory -Path $td)
$ver = Join-Path $root 'scripts\office_verifier_d139.ps1'
$alp = Join-Path $td 'allowlist.json'
$vp = Join-Path $td 'verify.jsonl'
$enc = New-Object System.Text.UTF8Encoding($false)
$good = '{"decision":"D-139","unfrozen":[],"unfreeze_scope":{},"limits":{"scripts/ci_regression.txt":50},"frozen":[],"tests":[]}'
$bad = '{"decision":"D-139","unfrozen":[],"unfreeze_scope":{},"limits":{"scripts/ci_regression.txt":1},"frozen":[],"tests":[]}'
$script:fail = 0
function T($n, $ok){ if($ok){ Write-Host ('[OK]   ' + $n) } else { Write-Host ('[FAIL] ' + $n); $script:fail = 1 } }
function Recs(){ if(Test-Path -LiteralPath $vp){ Get-Content -LiteralPath $vp -Encoding UTF8 | Where-Object { $_.Trim() -ne '' } } }
function Run($extra){
  $a = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $ver, '-TestDir', $td, '-BaseRef', 'HEAD') + $extra
  & powershell @a | Out-Null
  return $LASTEXITCODE
}
try {
  [System.IO.File]::WriteAllText($alp, $good, $enc)
  $e = Run @(); $r = @(Recs)
  T 'E1 PASS olcum -> exit 0 + 1 kayit (PASS)' ($e -eq 0 -and $r.Count -eq 1 -and ($r[0] | ConvertFrom-Json).verdict -eq 'PASS')
  $e = Run @(); $r = @(Recs)
  T 'E2 PASS tekrar -> yeni kayit YOK (tekillik)' ($e -eq 0 -and $r.Count -eq 1)
  [System.IO.File]::WriteAllText($alp, $bad, $enc)
  $h0 = (Get-FileHash -LiteralPath $vp -Algorithm SHA256).Hash
  $e = Run @('-DryRun'); $h1 = (Get-FileHash -LiteralPath $vp -Algorithm SHA256).Hash
  T 'E3 -DryRun + FAIL olcum -> exit 1, dosya DEGISMEZ' ($e -eq 1 -and $h0 -eq $h1)
  $e = Run @(); $r = @(Recs)
  $lastRec = $null; if($r.Count -gt 0){ $lastRec = $r[$r.Count - 1] | ConvertFrom-Json }
  T 'E4 PASS varken FAIL olcum -> exit 1 + FAIL kaydi EKLENIR (son kayit FAIL)' ($e -eq 1 -and $r.Count -eq 2 -and $lastRec.verdict -eq 'FAIL')
  T 'E5 FAIL kaydinda basarisiz check var (pass=false)' ($null -ne $lastRec -and @($lastRec.checks | Where-Object { $_.pass -eq $false }).Count -ge 1)
  T 'E6 ilk kayit korunur (append-only)' ($r.Count -eq 2 -and ($r[0] | ConvertFrom-Json).verdict -eq 'PASS')
  [System.IO.File]::WriteAllText($alp, $good, $enc)
  $e = Run @('-DryRun'); $r = @(Recs)
  T 'E7 -DryRun + PASS olcum -> exit 0, kayit sayisi ayni' ($e -eq 0 -and $r.Count -eq 2)
  $e = Run @(); $r = @(Recs)
  T 'E8 FAIL sonrasi PASS olcum -> PASS kaydi EKLENIR (3 kayit)' ($e -eq 0 -and $r.Count -eq 3 -and ($r[2] | ConvertFrom-Json).verdict -eq 'PASS')
  & powershell -NoProfile -ExecutionPolicy Bypass -File $ver -DryRun -TestDir $env:TEMP | Out-Null
  T 'E9 repo disi -TestDir -> RED (exit 2)' ($LASTEXITCODE -eq 2)
  # -BaseRef YOK = yerel mod: bu testin izlenmeyen gecici dosyalari unfrozen'da degil -> frozen ihlali olculmeli.
  $o = @(& powershell -NoProfile -ExecutionPolicy Bypass -File $ver -DryRun -TestDir $td); $e = $LASTEXITCODE
  T 'E10 frozen ihlali (allowlist disi dosya) -> FAIL (exit 1)' ($e -eq 1 -and @($o | Where-Object { ([string]$_).Contains('FAIL: frozen_src_m') }).Count -eq 1)
  $e = Run @('-DryRun', '-VerifierActor', 'github-actions')
  T 'E11 VerifierActor=github-actions elle verilemez -> RED (exit 2)' ($e -eq 2)
  & powershell -NoProfile -ExecutionPolicy Bypass -File $ver -DryRun -TestDir $td -BaseRef 'yok-boyle-bir-ref' | Out-Null
  T 'E12 cozulemeyen -BaseRef -> RED (exit 2)' ($LASTEXITCODE -eq 2)
} finally {
  foreach($f in @($alp, $vp)){ if(Test-Path -LiteralPath $f){ Remove-Item -LiteralPath $f } }
  if(Test-Path -LiteralPath $td){ Remove-Item -LiteralPath $td }
}
if($script:fail -ne 0){ Write-Host 'E2_TEST FAIL'; exit 1 }
Write-Host 'E2_TEST PASS'
exit 0
