$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location -LiteralPath $root
$vr = Join-Path $root 'office3d'
$vp = Join-Path $root 'superagent\04_docs_memory_context\qa_reports\D-135-verify.jsonl'
$al = Get-Content 'superagent\03_briefs\D-135_allowlist.json' -Raw -Encoding UTF8 | ConvertFrom-Json
$checks = New-Object System.Collections.ArrayList
function AddChk($n,$e,$a,$ok){ [void]$checks.Add([pscustomobject]@{name=$n;expected=$e;actual=$a;pass=[bool]$ok}) }
$n1=(Get-Content "$vr\office3d_console.js" -Encoding UTF8).Count; AddChk 'line_console' '<=210' "$n1" ($n1 -le 210)
$n2=(Get-Content 'tools\office_control.py' -Encoding UTF8).Count; AddChk 'line_control' "<=$($al.limits.'tools/office_control.py')" "$n2" ($n2 -le $al.limits.'tools/office_control.py')
$acao=(Select-String -Path 'tools\office_control.py' -Pattern 'Access-Control-Allow-Origin' -AllMatches | Measure-Object).Count; AddChk 'single_acao' '1' "$acao" ($acao -eq 1)
AddChk 'do_OPTIONS' 'present' ((Select-String -Path 'tools\office_control.py' -Pattern 'def do_OPTIONS' -Quiet)) ((Select-String -Path 'tools\office_control.py' -Pattern 'def do_OPTIONS' -Quiet))
# birlesik commit: D-134+D-135 izin union
$ex = 'office_events\.jsonl|verify\.jsonl|D-134|D-135|\.gitignore|office_control\.py|office_verifier_d124|office_verifier_d125|ofis_doktor'
$m=(git status --short | Select-String -Pattern '^ M|^M ' | Where-Object { $_.Line -notmatch $ex }).Count; AddChk 'frozen_src_m' '0' "$m" ($m -eq 0)
python scripts/office_control_cors_test.py | Out-Null; AddChk 'cors_H18_H23' 'exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
python tools/office_control.py --self-test | Out-Null; AddChk 'selftest' '16/16 exit0' "exit=$LASTEXITCODE" ($LASTEXITCODE -eq 0)
$ok=$true; foreach($f in @('office3d.js','office3d_console.js','office3d_anim.js','office3d_assets.js')){ node --check "$vr\$f" 2>&1 | Out-Null; if($LASTEXITCODE -ne 0){$ok=$false} }; AddChk 'node_check' 'exit0 x4' "all=$ok" $ok
$rok=$true; foreach($r in @('office_stream','office_dispatch','office_view','role_gate','compaction_policy','memory_recall','memory','skill_lint','incident_log','independent_audit','fleet')){ python ("tools/"+$r+".py") --self-test | Out-Null; if($LASTEXITCODE -ne 0){$rok=$false} }; AddChk 'regression' 'exit0' "all=$rok" $rok
$all=$true; foreach($c in $checks){ if(-not $c.pass){$all=$false} }
$need=$true
if(Test-Path $vp){ foreach($ln in (Get-Content $vp -Encoding UTF8 | Where-Object {$_.Trim() -ne ''})){ $o=$ln|ConvertFrom-Json; if($o.decision_id -eq 'D-135' -and $o.verdict -eq 'PASS'){ $need=$false } } }
if($need -and $all){ $rec=[ordered]@{decision_id='D-135';verdict='PASS';frozen_violations=0;builder_actor='kilo-code';verifier_actor='office-qa-lead';verified_at=(Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ');checks=$checks}; [System.IO.File]::AppendAllText($vp, ($rec|ConvertTo-Json -Depth 5 -Compress)+"`n", [System.Text.UTF8Encoding]::new($false)); Write-Host 'VERIFY PASS appended' } elseif(-not $all){ Write-Host 'MEASUREMENTS FAILED'; $checks | Where-Object {-not $_.pass} | ForEach-Object { Write-Host ("FAIL: " + $_.name + " actual=" + $_.actual) } } else { Write-Host 'PASS record present' }
python tools/role_gate.py --check D-135 commit COMMITTER rubi-committer
Write-Host "gate_exit=$LASTEXITCODE"