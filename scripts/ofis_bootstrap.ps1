# OFIS_BOOTSTRAP — D-134 tek seferlik ofis kurulumu (A-E). BUILDER: commit/verify YOK.
# Kullanim: powershell -NoProfile -ExecutionPolicy Bypass -File scripts\ofis_bootstrap.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$viewer = Join-Path $root 'office3d'
$eski = Join-Path (Split-Path -Parent $root) 'AGENT OS OFFICE 3D'
Set-Location -LiteralPath $root
function Olc($ad, $deger) { Write-Host ("  [{0}] {1}" -f $ad, $deger) }
function Baslik($t) { Write-Host ""; Write-Host ("=== " + $t + " ===") }

Baslik 'A) VIEWER REPO ICI'
if (Test-Path -LiteralPath $eski) {
  if (Test-Path -LiteralPath $viewer) { Write-Host "  HATA: hem '$eski' hem '$viewer' var; elle birlestir."; exit 1 }
  Move-Item -LiteralPath $eski -Destination $viewer
  Write-Host "  tasindi: $eski -> $viewer"
} else { Write-Host "  eski klasor yok; viewer zaten repo icinde." }
$refDosyalar = @('scripts\ofis_ac.ps1', 'scripts\office_verifier_d124.ps1', 'scripts\office_verifier_d125.ps1')
foreach ($f in $refDosyalar) {
  $p = Join-Path $root $f
  if (-not (Test-Path -LiteralPath $p)) { Olc $f 'YOK (atlandi)'; continue }
  $metin = Get-Content -LiteralPath $p -Raw -Encoding UTF8
  $yeni = $metin -replace [regex]::Escape('AGENT OS OFFICE 3D'), 'office3d'
  if ($yeni -ne $metin) { [System.IO.File]::WriteAllText($p, $yeni, [System.Text.UTF8Encoding]::new($false)); Olc $f 'guncellendi' } else { Olc $f 'degisiklik yok' }
}
$index = Join-Path $viewer 'index.html'
if (Test-Path -LiteralPath $index) {
  $ih = Get-Content -LiteralPath $index -Raw -Encoding UTF8
  Olc 'index.html OFFICE 3D basligi korundu' ($ih -match 'OFFICE 3D')
}
$kalan = Select-String -Path (Join-Path $root 'scripts\*.ps1') -Pattern 'AGENT OS OFFICE 3D' -SimpleMatch -ErrorAction SilentlyContinue
Olc 'kalan eski yol referansi (scripts)' (@($kalan).Count)

Baslik 'B) OFFICE_CONTROL --show-token'
python tools\office_control.py --self-test | Out-Null
Olc 'self-test exit' $LASTEXITCODE
$st = python tools\office_control.py --show-token 2>&1
Olc 'show-token exit (token dosyasi yoksa 2 normaldir)' $LASTEXITCODE
$tokYol = Join-Path ($env:LOCALAPPDATA + '\agent_os') 'control.token'
Olc 'token dosyasi (repo disi)' $tokYol
Olc 'token dosyasi repo icinde mi' ([bool]($tokYol -like ($root + '*')))
Olc 'control satir' (Get-Content tools\office_control.py -Encoding UTF8).Count

Baslik 'C) OFFICE3D_CONSOLE HATA AYRIMI'
node --check (Join-Path $viewer 'office3d_console.js')
Olc 'node --check exit' $LASTEXITCODE
Olc 'console satir' (Get-Content (Join-Path $viewer 'office3d_console.js') -Encoding UTF8).Count
node --import ./scripts/_three_register.mjs scripts\office3d_harness.mjs | Select-Object -Last 2
Olc 'harness exit' $LASTEXITCODE

Baslik 'D) OFIS_AC v3'
$ac = Join-Path $root 'scripts\ofis_ac.ps1'
Olc 'ofis_ac satir' (Get-Content $ac -Encoding UTF8).Count
$acMetin = Get-Content $ac -Raw -Encoding UTF8
Olc 'show-token cagrisi var' ($acMetin -match '--show-token')
Olc 'viewer yolu repo ici' ($acMetin -match "Join-Path \`$root 'office3d'")

Baslik 'E) MASAUSTU KISAYOLU'
$lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'OFIS_AC.lnk'
$ws = New-Object -ComObject WScript.Shell
$s = $ws.CreateShortcut($lnk)
$s.TargetPath = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$s.Arguments = '-NoProfile -ExecutionPolicy Bypass -File "' + $ac + '"'
$s.WorkingDirectory = $root
$s.IconLocation = (Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe') + ',0'
$s.Description = 'Agent OS Office 3D'
$s.Save()
Olc 'kisayol' $lnk
Olc 'kisayol var mi' (Test-Path -LiteralPath $lnk)

Baslik 'OZET'
python tools\office_control.py --self-test | Out-Null
Olc 'control self-test exit' $LASTEXITCODE
Olc 'git durumu (commit YOK)' ((git status --short | Measure-Object).Count.ToString() + ' satir')
Write-Host ""
Write-Host 'Ofis hazir. Bundan sonra masaustunde OFIS_AC''a cift tikla.'
