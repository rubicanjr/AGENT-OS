# OFIS_AC v3 — bridge 8765 + viewer 8899 + kontrol 8767 + tarayici. Token tazeler.
# Tek cift-tik: kapali portlar baslar, 8767 zaten aciksa token panoya YENIDEN kopyalanir.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$viewer = Join-Path $root 'office3d'
function Port-Acik($p){ $c = New-Object System.Net.Sockets.TcpClient; try { $c.Connect('127.0.0.1',$p); $true } catch { $false } finally { $c.Close() } }
function Basilat($p, $cmd, $etiket) {
  if (-not (Port-Acik $p)) {
    Start-Process powershell -ArgumentList '-NoExit','-Command',$cmd | Out-Null
    Write-Host ("{0} baslatildi ({1})" -f $etiket, $p)
  } else { Write-Host ("{0} zaten acik ({1})" -f $etiket, $p); return $false }
  return $true
}
Basilat 8765 ("Set-Location '" + $root + "'; python tools/office_bridge.py --serve") 'bridge' | Out-Null
Basilat 8899 ("Set-Location '" + $viewer + "'; python serve.py") 'viewer' | Out-Null
$kontrolYeni = Basilat 8767 ("Set-Location '" + $root + "'; python tools/office_control.py --serve") 'kontrol'

# KRITIK: 8767 zaten aciksa token dosyasi zaten var -> panoya tazele.
if (-not $kontrolYeni) {
  Start-Sleep -Milliseconds 400
  $cikti = & python (Join-Path $root 'tools\office_control.py') --show-token 2>&1
  $kod = $LASTEXITCODE
  if ($kod -eq 0) {
    Write-Host 'token panoya tazelendi.'
    Write-Host ("  " + ($cikti -join ' '))
  } else {
    Write-Host 'token tazelenemedi (sunucu yok): kontrol penceresini kapatip OFIS_AC''a tekrar tikla.'
    Write-Host ("  " + ($cikti -join ' '))
  }
} else {
  Write-Host 'kontrol baslatildi; token o pencerede + panoda (yeni token).'
}

Start-Sleep -Seconds 4
Start-Process 'http://127.0.0.1:8899/'
Write-Host 'Ofis hazir. Bu pencere 8 sn icinde kapanacak.'
Start-Sleep -Seconds 8
