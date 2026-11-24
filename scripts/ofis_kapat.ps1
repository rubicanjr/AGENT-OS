# OFIS_KAPAT (D-145): YALNIZ OFIS_AC'in baslattigi servisleri kapatir (PID dosyasi: %LOCALAPPDATA%\agent_os\ofis_pids.json).
# PID baska bir surece gecmisse (olusturma zamani farkli) o surece DOKUNULMAZ. Elle acilmis servis pencereleri kapatilmaz.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
& python (Join-Path $root 'scripts\ofis_servis.py') --kapat
$kod = $LASTEXITCODE
if ($kod -ne 0) { Write-Host ('UYARI: bazi servisler kapatilamadi (exit=' + $kod + '). Durum: python scripts\ofis_servis.py --durum') }
Write-Host 'Bu pencere 6 sn icinde kapanacak.'
Start-Sleep -Seconds 6
exit $kod
