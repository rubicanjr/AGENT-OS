# D-139 CI_VERIFIER (windows, Windows PowerShell 5.1). Paket kurulumu YOK, secret YOK; bu script aga CIKMAZ.
# 1) scripts/*.ps1 parse  2) python self-test + CORS + journal SHA  3) kapi self-test'leri + E2 testi  4) PR kararinin verifier'i -DryRun.
# PR karar kapisi (frozen, korunan yol, review, verify kaydi) AYRI `gate` job'udur (BASE'deki ci_gate.py, PR kodu kosmaz).
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$script:fail = 0
function Chk($n, $ok){ if($ok){ Write-Host ('[OK]   ' + $n) } else { Write-Host ('[FAIL] ' + $n); $script:fail = 1 } }
function Sub($ad, $dosya){
  $o = @(python $dosya --self-test); $rc = $LASTEXITCODE
  $son = ''; if($o.Count -gt 0){ $son = [string]$o[$o.Count - 1] }
  Chk ($ad + ' (' + $son + ')') ($rc -eq 0)
  if($rc -ne 0){ foreach($l in $o){ if(-not ([string]$l).StartsWith('[OK]')){ Write-Host ('  ' + $l) } } }
}
Write-Host ('PSVersion=' + $PSVersionTable.PSVersion.ToString())
Chk 'Windows PowerShell 5.x' ($PSVersionTable.PSVersion.Major -eq 5)
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)"
Chk 'python >=3.9' ($LASTEXITCODE -eq 0)

$ps1 = @(Get-ChildItem -LiteralPath (Join-Path $root 'scripts') -Filter '*.ps1' | Sort-Object Name)
foreach($f in $ps1){
  $tok = $null; $err = $null
  [void][System.Management.Automation.Language.Parser]::ParseFile($f.FullName, [ref]$tok, [ref]$err)
  Chk ('parse:' + $f.Name) (@($err).Count -eq 0)
  foreach($e in @($err)){ Write-Host ('  satir ' + $e.Extent.StartLineNumber + ': ' + $e.Message) }
}
Chk ('parse dosya sayisi >=18 (olculen=' + $ps1.Count + ')') ($ps1.Count -ge 18)

$journal = Join-Path $root 'office_events.jsonl'
$jVar = Test-Path -LiteralPath $journal
Chk 'journal mevcut (office_events.jsonl)' $jVar
$before = 'NOFILE'; if($jVar){ $before = (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash }
# scripts\ci_regression.txt: "modul asgari_OK". Asgari OK tabani ubuntu job'unda zorlanir; burada sayi log'a yazilir.
$nm = 0
foreach($line in @(Get-Content -LiteralPath (Join-Path $root 'scripts\ci_regression.txt') -Encoding UTF8)){
  $line = $line.Trim()
  if($line -eq '' -or $line.StartsWith('#')){ continue }
  $m = @($line -split '\s+')[0]
  if($m -cnotmatch '^[a-z0-9_]+$'){ Chk ('selftest:' + $m + ' gecersiz modul adi') $false; continue }
  $o = @(python ('tools\' + $m + '.py') --self-test); $rc = $LASTEXITCODE
  $okN = @($o | Where-Object { ([string]$_).Contains('[OK]') }).Count
  Chk ('selftest:' + $m + ' (exit=' + $rc + ', OK=' + $okN + ')') ($rc -eq 0)
  $nm = $nm + 1
}
Chk ('regresyon modul sayisi >=13 (olculen=' + $nm + ')') ($nm -ge 13)
python scripts\office_control_cors_test.py | Out-Null
Chk 'cors_H18_H23' ($LASTEXITCODE -eq 0)
Sub 'ci_gate --self-test' 'scripts\ci_gate.py'
Sub 'ofis_guncelle --self-test' 'scripts\ofis_guncelle.py'
Sub 'ofis_servis --self-test' 'scripts\ofis_servis.py'
Sub 'premium_eval_check --self-test (D-152)' 'scripts\premium_eval_check.py'
$o = @(python scripts\premium_eval_check.py); $rc = $LASTEXITCODE
$son = ''; if($o.Count -gt 0){ $son = [string]$o[$o.Count - 1] }
Chk ('premium_eval_check (repo) (' + $son + ')') ($rc -eq 0)
if($rc -ne 0){ foreach($l in $o){ if(-not ([string]$l).StartsWith('[OK]')){ Write-Host ('  ' + $l) } } }
Sub 'office_binding_check --self-test (D-151)' 'scripts\office_binding_check.py'
Sub 'review_precheck --self-test (D-167)' 'scripts\review_precheck.py'; Sub 'limit_scan --self-test (D-167)' 'scripts\limit_scan.py'; Sub 'verifier_copy_check --self-test (D-167)' 'scripts\verifier_copy_check.py'
python scripts\verifier_copy_check.py | Out-Null; Chk 'verifier_copy_check (repo): sablon-turevi kopyalar sablonla bayt-esit (D-167)' ($LASTEXITCODE -eq 0)
Sub 'test_office_pilot --self-test (D-221: D-209/D-210 pilot unittest)' 'tools\test_office_pilot.py'
Sub 'test_pilot_genel --self-test (D-231: genel serit unittest)' 'tools\test_pilot_genel.py'
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\on_kontrol.ps1') | Out-Null; Chk 'on_kontrol.ps1 argumansiz -> exit 2 (D-167)' ($LASTEXITCODE -eq 2)
$after = 'NOFILE'; if(Test-Path -LiteralPath $journal){ $after = (Get-FileHash -LiteralPath $journal -Algorithm SHA256).Hash }
Chk ('journal_sha_unchanged (' + $before + ')') ($jVar -and ($before -ceq $after))

& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $root 'scripts\office_verifier_e2_test.ps1')
Chk 'E2 testi (FAIL kaydi eklenir, DryRun yazmaz, frozen ihlali FAIL verir)' ($LASTEXITCODE -eq 0)

# Karar verifier'i -DryRun (limitler + frozen + testler). Kararin varligi/gecerliligi ci_gate.py'den sorulur (tek kaynak).
if($env:CI_EVENT -ceq 'pull_request'){
  $num = ([string](python scripts\ci_gate.py --decision --from-env)).Trim()
  Chk 'karar sorgusu (ci_gate --decision) exit 0' ($LASTEXITCODE -eq 0)
  if($num -cmatch '^[0-9]{3}$'){
    $vs = Join-Path $root ('scripts\office_verifier_d' + $num + '.ps1')
    & powershell -NoProfile -ExecutionPolicy Bypass -File $vs -DryRun -BaseRef ('origin/' + $env:CI_BASE_REF)
    Chk ('dryrun KOSULDU ve PASS: D-' + $num) ($LASTEXITCODE -eq 0)
  } else {
    Write-Host '[OK]   dryrun yok: PR''da gecerli karar (dal d-NNN-ad + allowlist + -DryRun verifier) yok; boyle bir PR yalniz docs-only olabilir, kod varsa ci_gate adimi FAIL verir'
  }
} else { Write-Host ('[OK]   dryrun yok: olay pull_request degil (' + $env:CI_EVENT + ')') }

$dirty = @(git status --porcelain).Count
Chk ('calisma agaci temiz (git status satir=' + $dirty + ')') ($dirty -eq 0)
if($script:fail -ne 0){ Write-Host 'CI_VERIFY FAIL'; exit 1 }
if($env:CI_EVENT -ceq 'pull_request'){ python scripts\ci_gate.py --emit-record --from-env }
Write-Host 'CI_VERIFY PASS'
exit 0
