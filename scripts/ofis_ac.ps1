# OFIS_AC v3 — bridge 8765 + viewer 8899 + kontrol 8767 + tarayici. Token tazeler.
# Tek cift-tik: kapali portlar baslar, 8767 zaten aciksa token panoya YENIDEN kopyalanir.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$viewer = Join-Path $root 'office3d'
# D-139: acilista guncelleme = scripts\ofis_guncelle.py (CI'da iki OS'ta test edilir). Yalniz CI'i yesil gecmis `stable` dali,
# yalniz ileri-sarma; agac temiz degilse guncelleme YOK. Gelen commit'ler + degisen dosyalar ekrana yazilir.
# Veto: git config --local agentos.guncelleme off. Guncelleme hatasi ofisi DURDURMAZ.
$script:Guncellendi = $false
try {
  & python (Join-Path $root 'scripts\ofis_guncelle.py') --repo $root
  if ($LASTEXITCODE -eq 10) { $script:Guncellendi = $true }
} catch { Write-Host ('UYARI: guncelleme denetimi calismadi: ' + $_.Exception.Message) }
function Port-Acik($p){ $c = New-Object System.Net.Sockets.TcpClient; try { $c.Connect('127.0.0.1',$p); $true } catch { $false } finally { $c.Close() } }
function Basilat($p, $cmd, $etiket) {
  if (-not (Port-Acik $p)) {
    Start-Process powershell -ArgumentList '-NoExit','-Command',$cmd | Out-Null
    Write-Host ("{0} baslatildi ({1})" -f $etiket, $p)
  } else { Write-Host ("{0} zaten acik ({1})" -f $etiket, $p); return $false }
  return $true
}
if ($script:Guncellendi -and ((Port-Acik 8765) -or (Port-Acik 8899) -or (Port-Acik 8767))) {
  Write-Host 'UYARI: guncelleme alindi ama ACIK servisler ESKI kodla calisiyor. Servis pencerelerini kapatip OFIS_AC''a tekrar tikla.'
}
Basilat 8765 ("Set-Location '" + $root + "'; python tools/office_bridge.py --serve") 'bridge' | Out-Null
Basilat 8899 ("Set-Location '" + $viewer + "'; python serve.py") 'viewer' | Out-Null
$t0 = Get-Date
$kontrolYeni = Basilat 8767 ("Set-Location '" + $root + "'; python tools/office_control.py --serve") 'kontrol'

# KRITIK: kontrol yeni basladiysa token dosyasi YENI yazilana kadar bekle (eski-token yarisi onlemi).
$lad = if ($env:LOCALAPPDATA) { $env:LOCALAPPDATA } else { $HOME }
$tf = Join-Path $lad 'agent_os\control.token'
$son = (Get-Date).AddSeconds(10)
if ($kontrolYeni) {
  Write-Host 'kontrol baslatildi; yeni token dosyasi bekleniyor...'
  while ((Get-Date) -lt $son) {
    if (Test-Path -LiteralPath $tf) {
      $lw = (Get-Item -LiteralPath $tf).LastWriteTime
      if ($lw -ge $t0) { break }
    }
    Start-Sleep -Milliseconds 250
  }
} else {
  while (-not (Test-Path -LiteralPath $tf) -and (Get-Date) -lt $son) { Start-Sleep -Milliseconds 250 }
}
if (-not (Test-Path -LiteralPath $tf)) {
  Write-Host 'token dosyasi 10 sn icinde hazir olmadi: kontrol penceresini kontrol et; sonra python tools/office_control.py --show-token calistir.'
} elseif ($kontrolYeni -and ((Get-Item -LiteralPath $tf).LastWriteTime -lt $t0)) {
  Write-Host 'yeni token dosyasi 10 sn icinde yazilmadi: kontrol penceresini kontrol et; sonra python tools/office_control.py --show-token calistir.'
} else {
  $cikti = & python (Join-Path $root 'tools\office_control.py') --show-token 2>&1
  $kod = $LASTEXITCODE
  if ($kod -eq 0) {
    Write-Host 'token panoya tazelendi.'
    Write-Host ("  " + ($cikti -join ' '))
  } else {
    Write-Host 'token tazelenemedi: kontrol penceresini kapatip OFIS_AC''a tekrar tikla veya python tools/office_control.py --show-token kos.'
    Write-Host ("  " + ($cikti -join ' '))
  }
}

Start-Sleep -Seconds 4
Start-Process 'http://127.0.0.1:8899/'
if ($script:Guncellendi) {
  Write-Host 'Ofis hazir. GUNCELLEME alindi: yukaridaki listeyi okuyabilmen icin bu pencere 45 sn acik kalacak.'
  Start-Sleep -Seconds 45
} else {
  Write-Host 'Ofis hazir. Bu pencere 8 sn icinde kapanacak.'
  Start-Sleep -Seconds 8
}
