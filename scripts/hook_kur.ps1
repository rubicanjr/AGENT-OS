Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
# D-172 hook_kur.ps1: tools/yerel_kapi.py'yi .git/hooks/pre-commit olarak kurar.
# Mevcut bir pre-commit varsa USTUNE YAZMAZ (fail-closed): uyarir, exit=2. Ag erisimi YOK, Invoke-Expression YOK.
# BOM'suz UTF-8 (INC-02), PS 5.1 uyumlu. Kullanim: powershell -ExecutionPolicy Bypass -File scripts/hook_kur.ps1

$hdk = Join-Path ".git" "hooks"
$hedef = Join-Path $hdk "pre-commit"

if(-not (Test-Path -LiteralPath ".git")){
    Write-Host "[HATA] repo koku degil (.git yok); script ilk satirda repo kokune konumlanir, bu satir ancak bozuk kurulumda gorulur"
    exit 2
}
if(Test-Path -LiteralPath $hedef){
    Write-Host ("[DUR] mevcut pre-commit var, USTUNE YAZILMAZ: " + (Resolve-Path -LiteralPath $hedef).Path)
    Write-Host "incele: Get-Content .git\hooks\pre-commit ; gercekten bu araca gecmek istiyorsan once elinle kaldir"
    exit 2
}
if(-not (Test-Path -LiteralPath (Join-Path "tools" "yerel_kapi.py"))){
    Write-Host "[HATA] tools/yerel_kapi.py yok; once D-172 Faz B commit'i gerekli"
    exit 2
}

$icerik = @'
#!/bin/sh
# D-172 yerel kapi (tools/yerel_kapi.py): commit'i kip kurallarina gore denetler. Salt-okur.
# Kurulum: scripts/hook_kur.ps1. Atlatma (--no-verify) git'in kendi bayragidir, YASAK (AGENTS.md).
# Kapi dosyasi bu dalda yoksa FAIL-CLOSED: commit durur (kullanici karari 2026-11-25; fail-open bypass olurdu).
if [ ! -f tools/yerel_kapi.py ]; then
  echo "[DUR] bu dalda D-172 yerel kapisi yok (tools/yerel_kapi.py)."
  echo "Bilerek atlamak icin: git commit --no-verify"
  exit 1
fi
python tools/yerel_kapi.py
exit $?
'@
$icerik = $icerik -replace "`r`n", "`n"

try{
    [System.IO.File]::WriteAllText((Join-Path (Get-Location).Path $hedef), $icerik, [System.Text.UTF8Encoding]::new($false))
}catch{
    Write-Host ("[HATA] yazilamadi: " + $hedef + " : " + $_.Exception.Message)
    exit 2
}

if(-not (Test-Path -LiteralPath $hedef)){
    Write-Host "[HATA] dosya yazildi ama bulunamiyor"
    exit 2
}
$satir = @(Get-Content -LiteralPath $hedef).Count
Write-Host ("[OK] kuruldu: " + $hedef + " satir=" + $satir + " exit=0")
Write-Host "dogrulama: bos bir commit denemesinde degil, gercek commit aninda kosar; kaldirmak icin .git/hooks/pre-commit dosyasini silin"
exit 0
