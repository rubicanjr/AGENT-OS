# OFIS_DOKTOR v1 — olcum -> teshis -> cozum (tek komut, tahmin yok)
function Port-Acik($p){ $c=New-Object System.Net.Sockets.TcpClient; try{ $c.Connect('127.0.0.1',$p); $true }catch{ $false } finally{ $c.Close() } }
$b = Port-Acik 8765; $v = Port-Acik 8899; $k = Port-Acik 8767
"bridge 8765 : $b"
"viewer 8899 : $v"
"control 8767: $k"
$health='YOK'; $icode='YOK'; $tokMatch='YOK'; $pf='YOK'; $acao='YOK'
$tf = Join-Path $env:LOCALAPPDATA 'agent_os\control.token'
$hasFile = Test-Path $tf
"token dosyasi: $hasFile"
$clip = (Get-Clipboard)
"pano uzunluk: $($clip.Length)"
if ($k) {
  try { $r = Invoke-WebRequest -Uri 'http://127.0.0.1:8767/health' -UseBasicParsing -TimeoutSec 3; $health = $r.StatusCode } catch { $health = 'NET_ERR' }
  "health: $health"
  if ($hasFile) {
    $fileTok = (Get-Content $tf -Raw).Trim()
    $tokMatch = ($clip.Trim() -eq $fileTok)
    try { $r2 = Invoke-WebRequest -Uri 'http://127.0.0.1:8767/intents' -Headers @{ 'X-Office-Token' = $fileTok; 'Origin' = 'http://127.0.0.1:8899' } -UseBasicParsing -TimeoutSec 3; $icode = $r2.StatusCode } catch { $icode = [int]$_.Exception.Response.StatusCode }
    "intents(dosya token): $icode"
    "pano==dosya token: $tokMatch"
  }
  # D-135: tarayici katmani sinyali — preflight + ACAO (CORS). Bu olcum yoksa CORS sessizce kirilir.
  try {
    $pfr = Invoke-WebRequest -Uri 'http://127.0.0.1:8767/intents' -Method Options -Headers @{ 'Origin' = 'http://127.0.0.1:8899'; 'Access-Control-Request-Method' = 'POST'; 'Access-Control-Request-Headers' = 'x-office-token' } -UseBasicParsing -TimeoutSec 3
    $pf = [int]$pfr.StatusCode
    $acao = if ($pfr.Headers['Access-Control-Allow-Origin']) { 'VAR' } else { 'YOK' }
  } catch {
    try { $pf = [int]$_.Exception.Response.StatusCode } catch { $pf = 'NET_ERR' }
    try { $acao = if ($_.Exception.Response.Headers['Access-Control-Allow-Origin']) { 'VAR' } else { 'YOK' } } catch { $acao = 'YOK' }
  }
  "preflight(OPTIONS): $pf"
  "ACAO: $acao"
}
Write-Host '--- TESHIS ---' -ForegroundColor Cyan
if (-not $b) { Write-Host 'TESHIS: bridge kapali | COZUM: OFIS_AC cift tik' -ForegroundColor Yellow }
if (-not $v) { Write-Host 'TESHIS: viewer kapali | COZUM: OFIS_AC cift tik' -ForegroundColor Yellow }
if (-not $k) { Write-Host 'TESHIS: control kapali | COZUM: OFIS_AC cift tik (veya python tools/office_control.py --serve)' -ForegroundColor Red }
elseif ($health -ne 200) { Write-Host "TESHIS: control bozuk (health=$health) | COZUM: control penceresini kapat, OFIS_AC cift tik" -ForegroundColor Red }
elseif ($pf -ne 204 -or $acao -ne 'VAR') { Write-Host "TESHIS: CORS kirik (preflight=$pf ACAO=$acao) | COZUM: D-135 patchini uygula/raporla" -ForegroundColor Red }
elseif ($icode -eq 401) { Write-Host 'TESHIS: token dosyasi gecersiz | COZUM: control penceresini kapat, OFIS_AC cift tik' -ForegroundColor Red }
elseif ($icode -eq 403) { Write-Host 'TESHIS: origin reddi | COZUM: tarayiciyi http://127.0.0.1:8899 adresinden ac' -ForegroundColor Red }
elseif ($tokMatch -ne $true) { Write-Host 'TESHIS: pano ezilmis (dosyadaki token saglam) | COZUM: python tools/office_control.py --show-token, sonra tarayicida Ctrl+V + BAGLAN' -ForegroundColor Yellow }
elseif ($icode -eq 200) { Write-Host 'TESHIS: sunucu+token saglam, CORS acik | COZUM: tarayicida Ctrl+F5 + BAGLAN (sayfa bayat)' -ForegroundColor Green }
else { Write-Host "TESHIS: bilinmeyen durum health=$health intents=$icode pf=$pf acao=$acao | COZUM: bu ciktiyi oldugu gibi getir" -ForegroundColor Red }