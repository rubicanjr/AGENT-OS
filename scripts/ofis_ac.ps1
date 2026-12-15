# OFIS_AC v4 - D-208: yerel, tek kullanimlik eslestirme.
# Servisler gizli baslar (D-145); gorunen TEK pencere bu betigin penceresidir.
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
# D-145: servisler GIZLI (penceresiz) baslar; terminal sekmesi/penceresi ACILMAZ. Ciktilari: %LOCALAPPDATA%\agent_os\logs\<servis>.log
# PID'ler %LOCALAPPDATA%\agent_os\ofis_pids.json'da; kapatmak icin scripts\ofis_kapat.ps1 (yalniz bu betigin baslattiklari).
$servis = Join-Path $root 'scripts\ofis_servis.py'
if ($script:Guncellendi) {
  Write-Host 'guncelleme alindi: OFIS_AC''in onceden baslattigi servisler yeni kodla yeniden baslatiliyor...'
  & python $servis --kapat
  $kapatKod = $LASTEXITCODE
  if ($kapatKod -ne 0) {
    Write-Host ('UYARI: onceki servisler KAPATILAMADI (exit=' + $kapatKod + '); ESKI kodla calismaya devam ediyor olabilirler. Durum: python scripts\ofis_servis.py --durum')
  }
  Write-Host 'yeni kodla (gizli) baslatilan servisler ve PID''leri:'
}
$t0 = Get-Date
$bas = @(& python $servis --baslat)
$basKod = $LASTEXITCODE
# Makine-okur satirlar (insan-okur mesaj metnine bagli DEGIL): YENI=<yeni baslayanlar>  KAYITSIZ=<portu acik ama OFIS_AC'in baslatmadiklari>
foreach ($l in $bas) { if (-not (([string]$l).StartsWith('YENI=') -or ([string]$l).StartsWith('KAYITSIZ='))) { Write-Host $l } }
if ($basKod -ne 0) {
  Write-Host ('UYARI: servis baslatma tam basarili degil (exit=' + $basKod + '; 1=baslamayan servis, 3=bozuk PID dosyasi saklandi, 4=baska OFIS_AC calisiyor). Loglar: %LOCALAPPDATA%\agent_os\logs')
}
$kayitsizSatir = [string](@($bas | Where-Object { ([string]$_).StartsWith('KAYITSIZ=') }) | Select-Object -Last 1)
if ($script:Guncellendi -and ($kayitsizSatir.Replace('KAYITSIZ=', '').Trim().Length -gt 0)) {
  Write-Host ('UYARI: guncelleme alindi ama OFIS_AC''in baslatmadigi ACIK servis(ler) ESKI kodla calisiyor: ' + $kayitsizSatir.Replace('KAYITSIZ=', '') + '. O sureci elle kapatip OFIS_AC''a tekrar tikla.')
}
$yeniSatir = [string](@($bas | Where-Object { ([string]$_).StartsWith('YENI=') }) | Select-Object -Last 1)
$kontrolYeni = (@($yeniSatir.Replace('YENI=', '').Split(',')) -ccontains 'kontrol')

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
if ($basKod -ne 0 -or $kayitsizSatir -cne 'KAYITSIZ=' -or
    -not (Test-Path -LiteralPath $tf) -or
    ($kontrolYeni -and ((Get-Item -LiteralPath $tf).LastWriteTime -lt $t0))) {
  Write-Host 'Servis sahipligi veya hazirlik dogrulanamadi. OFIS_DOKTOR ile kontrol edin.'
  exit 1
}

# PID kaydi ve dinleyen TCP sureci eslesmeden bileti tarayiciya verme.
try {
  $kayit = (Get-Content -LiteralPath (Join-Path $lad 'agent_os\ofis_pids.json') -Raw -ErrorAction Stop | ConvertFrom-Json).servisler
  $ports = @{bridge=8765; viewer=8899; kontrol=8767}
  $son = (Get-Date).AddSeconds(15)
  do {
    $dinleyen = @(Get-NetTCPConnection -LocalAddress '127.0.0.1' -State Listen -ErrorAction SilentlyContinue)
    $hazir = $true
    foreach ($ad in $ports.Keys) {
      $sahip = @($dinleyen | Where-Object { $_.LocalPort -eq $ports[$ad] })
      if ($sahip.Count -ne 1 -or $sahip[0].OwningProcess -ne $kayit.$ad.pid) { $hazir = $false }
    }
    if (-not $hazir) { Start-Sleep -Milliseconds 300 }
  } until ($hazir -or (Get-Date) -ge $son)
  if (-not $hazir) { throw 'ports' }
  & python (Join-Path $root 'tools\office_control.py') --open-office
  if ($LASTEXITCODE -ne 0) { throw 'pair' }
} catch {
  Write-Host 'Yerel eslestirme baslatilamadi. OFIS_DOKTOR ile kontrol edin.'
  exit 1
}
if ($script:Guncellendi) {
  Write-Host 'Ofis hazir. GUNCELLEME alindi: yukaridaki listeyi okuyabilmen icin bu pencere 45 sn acik kalacak.'
  Start-Sleep -Seconds 45
} else {
  Write-Host 'Ofis hazir. Bu pencere 8 sn icinde kapanacak.'
  Start-Sleep -Seconds 8
}
