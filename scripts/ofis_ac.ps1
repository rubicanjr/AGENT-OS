# OFIS_AC v3 — bridge 8765 + viewer 8899 + kontrol 8767 + tarayici. Token tazeler.
# Tek cift-tik: kapali portlar baslar, 8767 zaten aciksa token panoya YENIDEN kopyalanir.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
$viewer = Join-Path $root 'office3d'
# D-139: acilista guncelleme. Yalniz master dalinda, yalniz ileri-sarma (--ff-only).
# Izlenen dosyalarda degisiklik varsa (runtime jsonl haric) PULL YAPILMAZ, uyari yazilir. Hata ofisi DURDURMAZ.
$script:Guncellendi = $false
function Guncelle {
  try {
    $env:GIT_TERMINAL_PROMPT = '0'; $env:GCM_INTERACTIVE = 'never'
    $dal = (& git -C $root rev-parse --abbrev-ref HEAD 2>$null)
    if ($LASTEXITCODE -ne 0) { Write-Host 'guncelleme atlandi: git calismadi veya repo degil.'; return }
    if ($dal -ne 'master') { Write-Host ('guncelleme atlandi: dal master degil (' + $dal + ').'); return }
    $kirli = @(& git -C $root status --porcelain --untracked-files=no 2>$null | Where-Object {
      $y = $_.Substring(3).Trim().Trim('"')
      -not (($y -eq 'office_events.jsonl') -or ($y -match '-verify\.jsonl$'))
    })
    if ($kirli.Count -gt 0) {
      Write-Host ('UYARI: calisma agaci temiz degil (' + $kirli.Count + ' dosya); guncelleme YAPILMADI.')
      $kirli | Select-Object -First 5 | ForEach-Object { Write-Host ('  ' + $_) }
      return
    }
    $once = (& git -C $root rev-parse --short HEAD 2>$null)
    & git -C $root pull --ff-only origin master 2>&1 | Out-Null
    $kod = $LASTEXITCODE
    $sonra = (& git -C $root rev-parse --short HEAD 2>$null)
    if ($kod -ne 0) { Write-Host ('UYARI: git pull --ff-only basarisiz (exit=' + $kod + '); mevcut surumle devam (' + $once + ').') }
    elseif ($once -ne $sonra) { $script:Guncellendi = $true; Write-Host ('guncellendi: ' + $once + ' -> ' + $sonra) }
    else { Write-Host ('guncel (' + $once + ').') }
  } catch { Write-Host ('UYARI: guncelleme denetimi hata verdi: ' + $_.Exception.Message) }
}
Guncelle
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
Write-Host 'Ofis hazir. Bu pencere 8 sn icinde kapanacak.'
Start-Sleep -Seconds 8
