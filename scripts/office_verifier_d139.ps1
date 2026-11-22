# D-139 verifier (d129 deseni + -DryRun + errata E2: FAIL olcumu de kayda gecer).
# -DryRun : yalniz OLCUM; verify.jsonl'a YAZMAZ, gate KOSMAZ; exit 0=PASS, 1=FAIL (CI bunu kullanir).
# -BaseRef: degisen dosyalar `git diff --name-only <BaseRef>...HEAD` ile olculur (yoksa git status).
# -TestDir: test modu; allowlist.json + verify.jsonl bu dizinden okunur/yazilir (repo ICINDE olmali), gate KOSMAZ.
param([switch]$DryRun, [string]$BaseRef = '', [string]$TestDir = '', [string]$BuilderActor = 'devin', [string]$VerifierActor = 'rubi-verifier')
$ErrorActionPreference = 'Stop'
$did = 'D-139'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vp = Join-Path $root ('superagent\04_docs_memory_context\qa_reports\' + $did + '-verify.jsonl')
$alPath = Join-Path $root ('superagent\03_briefs\' + $did + '_allowlist.json')
if($TestDir -ne ''){
  $td = [System.IO.Path]::GetFullPath($TestDir)
  $rp = [System.IO.Path]::GetFullPath($root).TrimEnd('\') + '\'
  if(-not $td.StartsWith($rp, [System.StringComparison]::OrdinalIgnoreCase)){ Write-Host 'RED: TestDir repo disinda'; exit 2 }
  $vp = Join-Path $td 'verify.jsonl'; $alPath = Join-Path $td 'allowlist.json'
}
if(-not (Test-Path -LiteralPath $alPath)){ Write-Host ('RED: allowlist yok: ' + $alPath); exit 2 }
$al = Get-Content -LiteralPath $alPath -Raw -Encoding UTF8 | ConvertFrom-Json
if($al.decision -ne $did){ Write-Host 'RED: allowlist decision alani uyusmuyor'; exit 2 }
$checks = New-Object System.Collections.ArrayList
function AddChk($n,$e,$a,$ok){ [void]$checks.Add([pscustomobject]@{name=$n;expected=$e;actual=$a;pass=[bool]$ok}) }

# 1) Limitler: allowlist JSON'dan okunur (elle kopya YOK).
foreach($p in $al.limits.PSObject.Properties){
  $f = $p.Name; $lim = [int]$p.Value
  if(Test-Path -LiteralPath $f){
    $n = @(Get-Content -LiteralPath $f -Encoding UTF8).Count
    AddChk ('line:' + $f) ('<=' + $lim) "$n" ($n -le $lim)
  } else { AddChk ('line:' + $f) ('<=' + $lim) 'MISSING' $false }
}

# 2) frozen_src_m = 0: degisen her dosya `unfrozen` icinde olmali (runtime jsonl haric).
$unfrozen = @($al.unfrozen)
$changed = @(); $diffOk = $true
if($BaseRef -ne ''){
  $changed = @(git diff --name-only ($BaseRef + '...HEAD'))
  if($LASTEXITCODE -ne 0){ $diffOk = $false }
} else {
  $changed = @(git status --porcelain --untracked-files=all | ForEach-Object { $_.Substring(3).Trim() })
  if($LASTEXITCODE -ne 0){ $diffOk = $false }
}
$viol = @($changed | Where-Object { $_ -ne '' } | Where-Object {
  $isRuntime = ($_ -eq 'office_events.jsonl') -or ($_ -match '-verify\.jsonl$')
  -not (($unfrozen -contains $_) -or $isRuntime)
})
if($diffOk){ AddChk 'frozen_src_m' '0' "$($viol.Count)" ($viol.Count -eq 0) } else { AddChk 'frozen_src_m' '0' 'GIT_FAILED' $false }
foreach($v in $viol){ Write-Host ('allowlist disi degisiklik: ' + $v) }

# 3) Journal SHA256 testlerden ONCE.
$journal = Join-Path $root 'office_events.jsonl'
$shaBefore = if(Test-Path -LiteralPath $journal){ (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash } else { 'NOFILE' }

# 4) Testler: allowlist `tests` listesinden (ozel adlar: cors_H18_H23, journal_sha_unchanged).
foreach($t in @($al.tests)){
  if($t -eq 'journal_sha_unchanged'){ continue }
  if($t -eq 'cors_H18_H23'){
    python scripts/office_control_cors_test.py | Out-Null
    AddChk 'cors_H18_H23' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0); continue
  }
  if($t -notmatch '^[a-z0-9_]+$'){ AddChk ('selftest:' + $t) 'exit0' 'BAD_NAME' $false; continue }
  $mod = 'tools\' + $t + '.py'
  if(Test-Path -LiteralPath $mod){
    python $mod --self-test | Out-Null
    AddChk ('selftest:' + $t) 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
  } else { AddChk ('selftest:' + $t) 'exit0' 'MISSING' $false }
}

# 5) Journal SHA256 testlerden SONRA; ONCE ile AYNI olmali.
$shaAfter = if(Test-Path -LiteralPath $journal){ (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash } else { 'NOFILE' }
AddChk 'journal_sha_unchanged' 'same' "$shaBefore=$shaAfter" ($shaBefore -eq $shaAfter)

$failed = @($checks | Where-Object { -not $_.pass })
$all = ($failed.Count -eq 0)
$verdict = 'FAIL'; if($all){ $verdict = 'PASS' }
foreach($c in $failed){ Write-Host ('FAIL: ' + $c.name + ' expected=' + $c.expected + ' actual=' + $c.actual) }

if($DryRun){
  Write-Host ('DRYRUN ' + $did + ' verdict=' + $verdict + ' checks=' + $checks.Count + ' (verify kaydi YAZILMADI, gate KOSULMADI)')
  if($all){ exit 0 } else { exit 1 }
}

# 6) Kayit (append-only). E2: FAIL HER ZAMAN eklenir -> gate SON kaydi okudugu icin eski PASS gecersiz kalir.
#    PASS yalniz son kayit zaten bu kararin PASS'i degilse eklenir.
$last = $null
if(Test-Path -LiteralPath $vp){
  $lines = @(Get-Content -LiteralPath $vp -Encoding UTF8 | Where-Object { $_.Trim() -ne '' })
  if($lines.Count -gt 0){ $last = $lines[$lines.Count - 1] | ConvertFrom-Json }
}
$need = (-not $all) -or ($null -eq $last) -or ($last.verdict -ne 'PASS') -or ($last.decision_id -ne $did)
if($need){
  $rec = [ordered]@{decision_id=$did;verdict=$verdict;frozen_violations=[int]$viol.Count;builder_actor=$BuilderActor;verifier_actor=$VerifierActor;verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
  [System.IO.File]::AppendAllText($vp, ($rec | ConvertTo-Json -Depth 6 -Compress) + "`n", (New-Object System.Text.UTF8Encoding($false)))
  Write-Host ('VERIFY ' + $verdict + ' appended')
} else { Write-Host 'PASS record present' }
if(-not $all){ Write-Host 'MEASUREMENTS FAILED'; exit 1 }
if($TestDir -ne ''){ exit 0 }

# 7) Gate.
python tools/role_gate.py --check $did commit COMMITTER rubi-committer
$g = $LASTEXITCODE
Write-Host "gate_exit=$g"
exit $g
