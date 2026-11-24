Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# D-170 teslim sarmalayicisi (PS 5.1). YALNIZ INSAN kosar: onay klavyeden tam olarak EVET yazilarak verilir; onayi atlayan
# parametre YOKTUR ve EKLENMEZ (TRAP-D170-A). Hukum tools\teslim_plan.py'nindir (salt okur); bu dosya yalniz sirayi yurutur.
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\teslim.ps1 D-NNN ["commit mesaji"]     (yalniz bu iki konumsal arguman)
# Sira: 1 plan  2 plani goster  3 EVET onayi  4 git add (yalniz plan yollari)  5 git status --short  6 git commit (yalniz plan yollari)
#       7 scripts\on_kontrol.ps1 (FAIL -> push YOK)  8 git push origin <dal>  9 PR (gh varsa ve acik PR yoksa). Basarisiz adimdan sonrasi KOSMAZ.
# Dal ACMAZ / DEGISTIRMEZ, merge ETMEZ, office_events.jsonl'i eklemez / geri almaz. Toplu ekleme (-A, ".", -u) YOK: yollar tek tek verilir.
# Exit: 0 = teslim tamam, 1 = durduruldu (plan FAIL, onay yok, kapi FAIL, git hatasi), 2 = girdi/ortam hatasi.
$ErrorActionPreference = 'Stop'
$Karar = ''; $Mesaj = ''
if($args.Count -ge 1){ $Karar = [string]$args[0] }; if($args.Count -ge 2){ $Mesaj = [string]$args[1] }
function Dur($kod, $neden){ Write-Host ('[DUR] ' + $neden); Write-Host ('exit=' + $kod); exit $kod }
function Adim($ad){ Write-Host ($ad + ' exit=' + $LASTEXITCODE); if($LASTEXITCODE -ne 0){ Dur 1 ($ad + ' basarisiz; sonraki adimlar KOSMADI') } }
if($args.Count -gt 2 -or $Karar -cnotmatch '^D-[0-9]{3}\z' -or $Mesaj -match '["\\]'){ Dur 2 'kullanim: scripts\teslim.ps1 D-NNN ["commit mesaji"]  (baska parametre YOK; mesajda cift tirnak ve ters bolu olamaz)' }
if($Mesaj.Trim() -eq ''){ $Mesaj = $Karar + ' teslim' }

# 1-2) Plan: hukum ve cikti tools\teslim_plan.py'nin. Exit 0'da cikti = her satir bir yol + son satir ozet; ozetteki sayi dogrulanir.
$o = @(); $rc = 2
try { $o = @(python tools\teslim_plan.py $Karar); $rc = $LASTEXITCODE } catch { Write-Host ('[GIRDI] python kosulamadi: ' + $_.Exception.Message) }
foreach($l in $o){ Write-Host ([string]$l) }
Write-Host ('teslim_plan exit=' + $rc)
if($rc -eq 1){ Dur 1 'plan FAIL (yukaridaki satirlar); hicbir sey eklenmedi' } elseif($rc -ne 0){ Dur 2 'plan kosulamadi ya da girdi hatasi; hicbir sey eklenmedi' }
$yol = @(); for($i = 0; $i -lt $o.Count - 1; $i++){ $yol += [string]$o[$i] }
if($yol.Count -eq 0 -or ([string]$o[$o.Count - 1]) -cne ('TESLIM_PLAN PASS plan=' + $yol.Count) -or @($yol | Where-Object { $_ -cnotmatch '^[!#-\[\]-~]([ !#-\[\]-~]*[!#-\[\]-~])?\z' }).Count -gt 0){ Dur 2 'plan ciktisi ayristirilamadi (yol sayisi ozetle uyusmuyor ya da guvensiz yol); hicbir sey eklenmedi' }
$dal = ([string](git symbolic-ref --short HEAD)).Trim()
if($LASTEXITCODE -ne 0 -or $dal -eq ''){ Dur 2 'dal okunamadi (detached HEAD?); script dal ACMAZ' }
Write-Host ('TESLIM ' + $Karar + ': ' + $yol.Count + ' yol eklenecek | dal=' + $dal + ' | commit mesaji=' + $Mesaj)
if($dal -cnotmatch ('^d-' + $Karar.Substring(2) + '-')){ Write-Host ('[UYARI] dal "' + $dal + '" bu kararin dali gibi gorunmuyor (beklenen d-' + $Karar.Substring(2) + '-...); script dal ACMAZ / DEGISTIRMEZ') }

# 3) Onay: yalniz klavyeden, tam olarak EVET. Yonlendirilmis girdi (boru, dosya, NUL) onay SAYILMAZ.
if([Console]::IsInputRedirected){ Dur 1 'onay verilmedi: girdi yonlendirilmis (onay yalniz klavyeden okunur); hicbir sey eklenmedi' }
$onay = Read-Host 'Yukaridaki yollar eklenip commit + push edilecek. Onayliyorsaniz tam olarak EVET yazin (baska her girdi durdurur)'
if($onay -cne 'EVET'){ Dur 1 'onay verilmedi; hicbir sey eklenmedi' }

# 4-6) Yalniz plan yollari; --literal-pathspecs: yol asla desen ya da secenek olarak yorumlanmaz. Commit de yalniz bu yollari alir.
git --literal-pathspecs add -- $yol; Adim 'git add (yalniz plan yollari)'
git status --short; Adim 'git status --short'
git --literal-pathspecs commit -m $Mesaj -- $yol; Adim 'git commit (yalniz plan yollari)'

# 7) Push ONCESI kapi (D-167). FAIL -> push YOK; commit yerelde kalir.
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'on_kontrol.ps1') $Karar
if($LASTEXITCODE -ne 0){ Dur 1 ('on_kontrol exit=' + $LASTEXITCODE + ': PUSH EDILMEDI (commit yerelde duruyor)') }

# 8-9) Push (yalniz bu dal, zorlamasiz) ve PR.
git push origin ('refs/heads/' + $dal + ':refs/heads/' + $dal); Adim 'git push'
if($null -eq (Get-Command gh -ErrorAction SilentlyContinue)){ Write-Host '[BILGI] gh yok, PR''i elle ac' }
else {
  $acik = ([string](gh pr list --head $dal --state open --json number --jq length)).Trim()
  if($LASTEXITCODE -ne 0 -or $acik -cnotmatch '^[0-9]+\z'){ Dur 1 ('push YAPILDI; gh pr list exit=' + $LASTEXITCODE + ', PR''i elle kontrol et') }
  if($acik -ceq '0'){ gh pr create --head $dal --title $Mesaj --body ($Karar + ' teslim (scripts/teslim.ps1)'); Adim 'gh pr create' }
  else { Write-Host ('[BILGI] bu dal icin acik PR var (' + $acik + '); yeni PR ACILMADI') }
}
Write-Host 'TESLIM TAMAM'; Write-Host 'exit=0'; exit 0
