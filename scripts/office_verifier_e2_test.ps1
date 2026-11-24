# D-139 errata E2 testi: PASS kaydi varken olcum FAIL olursa FAIL kaydi EKLENIR; -DryRun hic yazmaz; frozen ihlali FAIL verir.
# Gercek verify.jsonl'a YAZMAZ: repo icinde gecici dizin (-TestDir), sonunda silinir.
# E13-E22 (journal fail-closed): sahte journal YALNIZ gecici dizinde; gercek office_events.jsonl ve gercek D-139 verify kaydi yalniz OKUNUR (varlik + SHA256).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$td = Join-Path $root ('_e2_tmp_' + [guid]::NewGuid().ToString('N').Substring(0, 8))
[void](New-Item -ItemType Directory -Path $td)
$ver = Join-Path $root 'scripts\office_verifier_d139.ps1'
$alp = Join-Path $td 'allowlist.json'
$vp = Join-Path $td 'verify.jsonl'
$jp = Join-Path $td 'office_events.jsonl'; $lk = $null
$enc = New-Object System.Text.UTF8Encoding($false)
$fake = '{"e":"d161-sahte-journal"}' + "`n"; $zero = 'E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855'
$realJ = Join-Path $root 'office_events.jsonl'; $realV = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-139-verify.jsonl'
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
function Sha($p){ if(Test-Path -LiteralPath $p -PathType Leaf){ return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash }; return 'YOK' }
function RunO($extra){  # Run ile ayni cagri; cikti satirlari $script:out, exit kodu $script:rc
  $a = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', $ver, '-TestDir', $td, '-BaseRef', 'HEAD') + $extra
  $script:out = @(& powershell @a | ForEach-Object { [string]$_ }); $script:rc = $LASTEXITCODE
}
function Has($t){ return @($script:out | Where-Object { $_.Contains($t) }).Count }
function Last(){ $r = @(Recs); if($r.Count -gt 0){ return ($r[$r.Count - 1] | ConvertFrom-Json) }; return $null }
function Bad($rec){ if($null -eq $rec){ return @() }; return @($rec.checks | Where-Object { $_.pass -eq $false }) }
$rj0 = Sha $realJ; $rv0 = Sha $realV
try {
  [System.IO.File]::WriteAllText($jp, $fake, $enc)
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
  # E13-E22: E12 sonunda 3 kayit (PASS, FAIL, PASS), allowlist "iyi". Sahte journal durumu degistirilir; gercek journal'a DOKUNULMAZ.
  $r12 = @(Recs); Remove-Item -LiteralPath $jp
  $h0 = Sha $vp; RunO @('-DryRun'); $f = @($script:out | Where-Object { $_.StartsWith('FAIL:') })
  T 'E13 journal YOK + -DryRun -> exit 1, kayit DEGISMEZ, TAM 1 FAIL satiri (journal_sha_unchanged, MISSING=MISSING), TEST MODU satiri' ($script:rc -eq 1 -and $h0 -ceq (Sha $vp) -and $f.Count -eq 1 -and $f[0].Contains('journal_sha_unchanged') -and $f[0].Contains('actual=MISSING=MISSING') -and (Has 'TEST MODU (gercek kayit/kapi YOK)') -eq 1)
  $e = Run @(); $r = @(Recs); $l = Last; $b = @(Bad $l)
  T 'E14 journal YOK + normal -> exit 1, FAIL kaydi EKLENIR (4), tek basarisiz kontrol journal_sha_unchanged' ($e -eq 1 -and $r.Count -eq 4 -and $l.verdict -ceq 'FAIL' -and $b.Count -eq 1 -and $b[0].name -ceq 'journal_sha_unchanged')
  [void](New-Item -ItemType Directory -Path $jp)
  $h0 = Sha $vp; RunO @('-DryRun')
  T 'E15 journal yolu DIZIN + -DryRun -> exit 1, kayit DEGISMEZ, NOT_A_FILE=NOT_A_FILE' ($script:rc -eq 1 -and $h0 -ceq (Sha $vp) -and (Has 'actual=NOT_A_FILE=NOT_A_FILE') -eq 1)
  $e = Run @(); $r = @(Recs); $l = Last
  T 'E16 journal yolu DIZIN + normal -> exit 1, FAIL kaydi EKLENIR (5)' ($e -eq 1 -and $r.Count -eq 5 -and $l.verdict -ceq 'FAIL')
  Remove-Item -LiteralPath $jp; [System.IO.File]::WriteAllText($jp, $fake, $enc)
  $lk = [System.IO.File]::Open($jp, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
  $h0 = Sha $vp; RunO @('-DryRun')
  T 'E17 journal OKUNAMIYOR (kilitli) + -DryRun -> exit 1, kayit DEGISMEZ, UNREADABLE=UNREADABLE' ($script:rc -eq 1 -and $h0 -ceq (Sha $vp) -and (Has 'actual=UNREADABLE=UNREADABLE') -eq 1)
  $e = Run @(); $r = @(Recs); $l = Last
  T 'E18 journal OKUNAMIYOR (kilitli) + normal -> exit 1, FAIL kaydi EKLENIR (6)' ($e -eq 1 -and $r.Count -eq 6 -and $l.verdict -ceq 'FAIL')
  $lk.Dispose(); $lk = $null; [System.IO.File]::WriteAllText($jp, '', $enc)
  $e = Run @('-DryRun'); $r = @(Recs)
  T 'E19 journal BOS (0 bayt) + -DryRun -> exit 0, kayit sayisi ayni (6)' ($e -eq 0 -and $r.Count -eq 6 -and (Get-Item -LiteralPath $jp).Length -eq 0)
  $e = Run @(); $r = @(Recs); $l = Last; $j = @(); if($null -ne $l){ $j = @($l.checks | Where-Object { $_.name -ceq 'journal_sha_unchanged' }) }
  T 'E20 journal BOS + normal -> exit 0, PASS kaydi EKLENIR (7), actual = bos dosya SHA256 iki kez' ($e -eq 0 -and $r.Count -eq 7 -and $l.verdict -ceq 'PASS' -and $j.Count -eq 1 -and $j[0].actual -ceq ($zero + '=' + $zero))
  T 'E21 ilk 3 kayit E12 sonundakiyle bayt-esit (append-only)' ($r12.Count -eq 3 -and $r.Count -eq 7 -and $r[0] -ceq $r12[0] -and $r[1] -ceq $r12[1] -and $r[2] -ceq $r12[2])
  T 'E22 gercek journal basta ve sonda MEVCUT + SHA256 ayni; gercek D-139 verify kaydi yoksa yok kalir, varsa SHA256 ayni' (($rj0 -cmatch '^[0-9A-F]{64}$') -and ((Sha $realJ) -ceq $rj0) -and ((Sha $realV) -ceq $rv0))
} finally {
  if($null -ne $lk){ $lk.Dispose() }
  foreach($f in @($alp, $vp, $jp)){ if(Test-Path -LiteralPath $f){ Remove-Item -LiteralPath $f } }
  if(Test-Path -LiteralPath $td){ Remove-Item -LiteralPath $td }
}
if($script:fail -ne 0){ Write-Host 'E2_TEST FAIL'; exit 1 }
Write-Host 'E2_TEST PASS'
exit 0
