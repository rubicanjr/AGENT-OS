# D-225 verifier (d129 deseni + -DryRun + errata E2: FAIL olcumu de kayda gecer).
# -DryRun : yalniz OLCUM; verify.jsonl'a YAZMAZ, gate KOSMAZ; exit 0=PASS, 1=FAIL (CI bunu kullanir).
# -BaseRef: degisen dosyalar `git diff --name-only --no-renames <BaseRef>...HEAD` ile olculur (yoksa git status).
#           Frozen olcumu TEK kaynakta: scripts/ci_gate.py --frozen-only (harf duyarli; CI'da negatif testleri kosar).
# -TestDir: test modu; allowlist.json + verify.jsonl bu dizinden okunur/yazilir, journal bu dizindeki office_events.jsonl'dan OKUNUR (repo ICINDE olmali), gate KOSMAZ.
param([switch]$DryRun, [string]$BaseRef = '', [string]$TestDir = '', [string]$BuilderActor = 'devin', [string]$VerifierActor = 'rubi-verifier')
$ErrorActionPreference = 'Stop'
$did = 'D-225'
if(@('devin','kilo-code','claude-code','cowork') -cnotcontains $BuilderActor){ Write-Host 'RED: BuilderActor izinli listede degil'; exit 2 }
if(@('rubi-verifier','office-qa-lead') -cnotcontains $VerifierActor){ Write-Host 'RED: VerifierActor izinli listede degil (github-actions kaydini yalniz ci_gate.py --emit-record uretir)'; exit 2 }
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vp = Join-Path $root ('superagent\04_docs_memory_context\qa_reports\' + $did + '-verify.jsonl')
$alPath = Join-Path $root ('superagent\03_briefs\' + $did + '_allowlist.json')
if($TestDir -ne ''){
  $td = [System.IO.Path]::GetFullPath($TestDir)
  $ds = [System.IO.Path]::DirectorySeparatorChar; $rp = [System.IO.Path]::GetFullPath($root).TrimEnd($ds) + $ds
  if(-not $td.StartsWith($rp, [System.StringComparison]::OrdinalIgnoreCase)){ Write-Host 'RED: TestDir repo disinda'; exit 2 }
  $vp = Join-Path $td 'verify.jsonl'; $alPath = Join-Path $td 'allowlist.json'
}
if(-not (Test-Path -LiteralPath $alPath)){ Write-Host ('RED: allowlist yok: ' + $alPath); exit 2 }
$al = Get-Content -LiteralPath $alPath -Raw -Encoding UTF8 | ConvertFrom-Json
if($al.decision -cne $did){ Write-Host 'RED: allowlist decision alani uyusmuyor'; exit 2 }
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

# 2) frozen_src_m = 0: degisen her dosya `unfrozen` icinde olmali. Olcum ci_gate.py'de (rename gorunur, harf duyarli;
#    -BaseRef modunda journal degisikligi ihlal, verify kaydi yalniz append-only; yerel modda runtime jsonl muaf).
if($BaseRef -ne ''){
  if($BaseRef.StartsWith('-')){ Write-Host 'RED: BaseRef secenek gibi baslayamaz'; exit 2 }
  git rev-parse --verify --quiet ($BaseRef + '^{commit}') | Out-Null
  if($LASTEXITCODE -ne 0){ Write-Host ('RED: BaseRef cozulemedi: ' + $BaseRef); exit 2 }
}
$ga = @('scripts/ci_gate.py', '--frozen-only', '--allowlist', $alPath)
if($BaseRef -ne ''){ $ga += @('--base', $BaseRef) }
$fo = @(python @ga); $foExit = $LASTEXITCODE
$violN = -1
foreach($l in $fo){
  if(([string]$l) -cmatch '^FROZEN_VIOLATIONS=([0-9]+)$'){ $violN = [int]$Matches[1] } else { Write-Host $l }
}
if($foExit -eq 0 -and $violN -ge 0){ AddChk 'frozen_src_m' '0' "$violN" ($violN -eq 0) } else { $violN = 1; AddChk 'frozen_src_m' '0' 'GIT_FAILED' $false }

# 3) Journal SHA256 testlerden ONCE. Fail-closed: journal yok / dosya degil / okunamiyor -> SHA256 yerine sentinel doner, kontrol FAIL olur.
$journal = Join-Path $root 'office_events.jsonl'
if($TestDir -ne ''){ $journal = Join-Path $td 'office_events.jsonl'; Write-Host 'TEST MODU (gercek kayit/kapi YOK)' }
function JSha($p){
  try {
    if(-not (Test-Path -LiteralPath $p)){ return 'MISSING' } elseif(-not (Test-Path -LiteralPath $p -PathType Leaf)){ return 'NOT_A_FILE' }
    $h = [string](Get-FileHash -LiteralPath $p -Algorithm SHA256 -ErrorAction Stop).Hash
    if($h -cmatch '^[0-9A-F]{64}$'){ return $h } else { return 'UNREADABLE' }
  } catch { return 'UNREADABLE' }
}
$shaBefore = JSha $journal

# 4) Testler: allowlist `tests` listesinden (ozel adlar: cors_H18_H23, journal_sha_unchanged).
foreach($t in @($al.tests)){
  if($t -ceq 'journal_sha_unchanged'){ continue }
  if($t -ceq 'cors_H18_H23'){
    python scripts/office_control_cors_test.py | Out-Null
    AddChk 'cors_H18_H23' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0); continue
  }
  if($t -cnotmatch '^[a-z0-9_]+$'){ AddChk ('selftest:' + $t) 'exit0' 'BAD_NAME' $false; continue }
  $mod = 'tools\' + $t + '.py'
  if(-not (Test-Path -LiteralPath $mod)){ $mod = 'scripts\' + $t + '.py' }
  if(Test-Path -LiteralPath $mod){
    # PS 5.1 NativeCommandError tuzagi: stderr yazan python (unittest/progress) EAP=Stop altinda scripti oldurur — cagrida gecici Continue
    $eapYedek = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
    $stout = python $mod --self-test 2>&1 | Out-String
    $stexit = $LASTEXITCODE
    $ErrorActionPreference = $eapYedek
    # bos cikti + exit 0 fail-open'du (self-test girisi olmayan modul hic test kosmadan geciyordu) — artik FAIL
    $stlen = 0; if($stout){ $stlen = $stout.Trim().Length }
    $stpass = ($stexit -eq 0) -and ($stlen -gt 0)
    AddChk ('selftest:' + $t) 'exit0+output' "exit=$stexit outlen=$stlen" $stpass
  } else { AddChk ('selftest:' + $t) 'exit0' 'MISSING' $false }
}

# 5) Journal SHA256 testlerden SONRA; PASS <=> iki okuma da gecerli SHA256 (64 hex) VE birbirine esit.
$shaAfter = JSha $journal
AddChk 'journal_sha_unchanged' 'same' "$shaBefore=$shaAfter" (($shaBefore -cmatch '^[0-9A-F]{64}$') -and ($shaBefore -ceq $shaAfter))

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
  $rec = [ordered]@{decision_id=$did;verdict=$verdict;frozen_violations=[int]$violN;builder_actor=$BuilderActor;verifier_actor=$VerifierActor;verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}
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
