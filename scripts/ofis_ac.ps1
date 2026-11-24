# OFIS_AC v3 — bridge 8765 + viewer 8899 + kontrol 8767 + tarayici. Token tazeler.
# Tek cift-tik: kapali portlar baslar, 8767 zaten aciksa token panoya YENIDEN kopyalanir.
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
if (-not (Test-Path -LiteralPath $tf)) {
  Write-Host 'token dosyasi 10 sn icinde hazir olmadi: %LOCALAPPDATA%\agent_os\logs\kontrol.log dosyasina bak; sonra python tools/office_control.py --show-token calistir.'
} elseif ($kontrolYeni -and ((Get-Item -LiteralPath $tf).LastWriteTime -lt $t0)) {
  Write-Host 'yeni token dosyasi 10 sn icinde yazilmadi: %LOCALAPPDATA%\agent_os\logs\kontrol.log dosyasina bak; sonra python tools/office_control.py --show-token calistir.'
} else {
  $cikti = & python (Join-Path $root 'tools\office_control.py') --show-token 2>&1
  $kod = $LASTEXITCODE
  if ($kod -eq 0) {
    Write-Host 'token panoya tazelendi.'
    Write-Host ("  " + ($cikti -join ' '))
  } else {
    Write-Host 'token tazelenemedi: scripts\ofis_kapat.ps1 calistirip OFIS_AC''a tekrar tikla veya python tools/office_control.py --show-token kos.'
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
