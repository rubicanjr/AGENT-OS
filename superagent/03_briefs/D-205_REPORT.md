# D-205 · Canlı 3D ofis aday raporu

PR tabanı D-206 #57 (`0fb67d21d94d5adf26ce2a5e2981071d551c383e`). D-204 ek düzeltmesi `cc2fba04dca29fd7e159784ad71a3d00b1cceebd` bu tabanda. İlk yerel D-205 adayı `7036d77` üzerine görev kartı düzeltmesi uygulandı.

## Uygulama

- 8899 yalnız sekiz viewer kaynağını, 11 GLB ve üç önizleme modülünü sunuyor. `/` ve `/index.html` aynı kaynaktır. Git dışındaki 14 girdinin içeriği SHA256 ile sınanıyor.
- `AGENT_OS_3D_YERLESIM/layout.js` içindeki model ve yerleşim verisi ile yerel Three.js yükleyicisi kullanıldı. Modeller `superagent/09_visualization` altında. Eksik yerel modülde varsayılan sahne, eksik modelde ilgili hazır öğe kullanılır.
- Özel karakterler rol adına göre mevcut hareket grubuna bağlandı. Durum halkası, karar balonu, fareyle bilgi kartı ve görev panosu Bridge verisini izliyor. Tek parçalı GLB çalışırken monitöre dönerek sandalyenin yanında ayakta durur.
- Scope Ladder adım 3. Mevcut JS yerleşimi ve animasyon işlevleri Python standart kütüphanesiyle kullanıldı.

## Windows yerel ölçümleri

| Ölçüm | Sonuç | Çıkış |
| --- | --- | --- |
| A* önce ve sonra | 33/33 | 0 |
| Sahne ve konsol önce ve sonra | 30/30 | 0 |
| JS sözdizimi önce ve sonra | 5/5 ve 6/6 | 0 |
| `python -B scripts/office3d_d205_test.py` | 3/3 HTTP testi, 11 GLB ve 3 modül diskle eşit | 0 |
| `python -B tools/office_bridge.py --self-test` | 27/27 | 0 |
| `python -B tools/office_stream.py --self-test` | 22/22 | 0 |
| İlk kısayol kabulü | İlk çizim öncesi eski istasyon konumu okundu | 1 |
| İkinci kısayol kabulü | Konum bağlama sırasında güncellendi, beş istasyon testi eklendi | 0 |

Kısayol test ve normal günlükle ayrı ayrı başlatıldı. Chrome 8899 üzerinden BRIDGE ONLINE, 11/11 HTTP 200 GLB, 24 görünür yerleşim, 5 pano sütunu, 0 model hatası. Bridge, Control ve Viewer READY.

Ayrı günlükte D205-GLB-01 için BUILDER konumu (x, z) sırasıyla SCHEDULED (-1.38, 2.54), IN_PROGRESS (-0.82, 2.54), WAITING_DECISION (0.309, 0.9511) ve DONE (1.1, 2.8). Üç geçişte hareket gözlendi. Diğer dört rol sabit kaldı. Karar aşamasında kart rolü, görev kimliğini ve durumu gösterdi. Pano ve karar balonu eşleşti.

Normal kısayol yeniden açıldı. MAIN günlüğünde 10 olay, önce ve sonra SHA256 `16e5e94f5598e0ddfdab24c47e37ce90bd39f7d3ebdbdda944e2e869b73a30c0`.
Windows kanıtları tarihli arşivde `rapor/D-205/kabul2` altında. Sonuç kaydı SHA256 `6338aa6f46c54c6ea6f3c328b55959009f7085bd424f68dcabd5773ce90a5754`.

Güncel ürün adayı `bc4d2d32aee5b6410ea2cf4637f2afe3f3c54938` için tekrar ölçümü (Windows, `rapor/D-205/pr-bc4d2d3`): belgelenen temiz kurulumda 14/14 SHA256 eşleşti, HTTP 3/3. Kısayol ve dört durum geçti, normal günlük özeti korundu. Sonuç SHA256 `e16fbedb7f5dee10e02d281f99c50b0ed284fb1237b24401f2c3e8507a800d05`.

## Görev kartı regresyonu

`fd30b46` üzerinde COMMITTER önceki işte ON_HOLD iken `chat_vazgec` olayı CHAT kartında da ON_HOLD gösterdi. Kart artık görev kimliğini pano satırıyla eşliyor. Satır henüz gelmediyse yalnız o olayın geçerli geçişi kullanılıyor.
Windows kabul koşusunda dört BUILDER durumundan sonra aynı ayrı günlüğe COMMITTER için HOLD-01 / TRANSITION:ON_HOLD ve CHAT / chat_vazgec eklendi. Kart ve pano CHAT için SCHEDULED, HOLD-01 için pano ve karakter ON_HOLD gösterdi. Çıkış 0, normal günlük özeti korundu. Sonuç kaydı SHA256 `aa7b0ff88a264f3456f75616b2b4ecd34b1d1d6aeed29478eb50dcf899a9e42f`.

## Temiz Windows kurulumu

Yeni klonda `d-205-canli-ofis-pr` dalını açın. Git yalnız standart sahneyi ve Three.js çekirdeğini getirir. Özel görünüm için yetkili operatörden 8901 dosyalarını aşağıdaki iki klasörün göreli yollarıyla, satır sonlarını değiştirmeden alın. Birincil kaynak `Projects\AGENT-OS-MAIN`, doğrulanmış yedek `Projects\AGENT-OS-Arsiv\2026-12-13_2004\temiz` altındadır. Başka makinede `$source` değişkenini teslim edilen iki klasörün üst dizinine ayarlayın.

PowerShell 5.1 ile temiz klonun kökünde çalıştırın. Önce 14 kaynağın tamamı `office3d/serve.py` içindeki SHA256 değerleriyle karşılaştırılır. Hedefte mevcut dosya varsa işlem durur. Bu dosyalar yerel kalır, commit kapsamına girmez.

```powershell
$ErrorActionPreference = 'Stop'
$source = Join-Path $env:USERPROFILE 'Projects\AGENT-OS-Arsiv\2026-12-13_2004\temiz'
$root = (Get-Location).Path
$files = foreach ($line in Get-Content -LiteralPath (Join-Path $root 'office3d\serve.py') -Encoding UTF8) {
    if ($line -cmatch '^    "([^"]+\.(glb|js))": "([a-f0-9]{64})",$') {
        $folder = if ($Matches[2] -eq 'glb') { 'superagent\09_visualization' } else { 'AGENT_OS_3D_YERLESIM' }
        $rel = Join-Path $folder $Matches[1]
        $src = Join-Path $source $rel
        $dst = Join-Path $root $rel
        if (Test-Path -LiteralPath $dst) { throw "Existing file $rel" }
        if ((Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash -ne $Matches[3]) { throw "SHA256 $rel" }
        [pscustomobject]@{ Source = $src; Target = $dst }
    }
}
if ($files.Count -ne 14) { throw 'Expected 11 GLB files and 3 JS modules' }
foreach ($file in $files) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($file.Target))
    [IO.File]::Copy($file.Source, $file.Target, $false)
}
python -B scripts/office3d_d205_test.py
if ($LASTEXITCODE -ne 0) { throw 'D-205 HTTP' }
```

Beklenen sonuç 3/3, atlanan test 0. Yalın klonda `test_local_assets` atlanır. Yerleşim `layout.js` üzerinden eşlenir. `vendor/loaders/GLTFLoader.js`, `vendor/utils/BufferGeometryUtils.js` ve yerleşim modülü canlı ofisin `three` eşlemesini kullanır. Modeller gömülü kaynaklı GLB 2.0 dosyalarıdır. 14 dosyanın toplam boyutu 17.544.742 bayttır.

## Git indeksindeki içerikler

Raporun kendi özeti hariç, Git satır sonu normalizasyonu sonrasında ölçüldü.

| Dosya | Satır / sınır | SHA256 |
| --- | --- | --- |
| superagent/03_briefs/D-205_BRIEF.md | 50 / 65 | 140317da17e1210c2987763e4cd68b8c536c94ad6d890ff07af51cd58d9db943 |
| superagent/03_briefs/D-205_allowlist.json | 52 / 85 | dd6f6e271a4f6b96773c567f5cefd2c2535001b72a75084a0278bb7d28989285 |
| superagent/00_charter/DECISION_LOG.md | 283 / 320 | 88514616f4f5e43b404c69952da2f387e5a5362a3d628ff976687a34bb773c8c |
| scripts/office_verifier_d205.ps1 | 113 / 135 | c3757b22682cd249a5bea9686c8f6c384efbae043485806eb58f3f1b07252603 |
| office3d/serve.py | 125 / 160 | 336ca7e472ea34095eb79db3d61a2ec1e36b121bae5c6efb2ea916d6dfc1db92 |
| office3d/office3d.js | 279 / 320 | 30f26007703de2dae1a66315ed6488d9dc2ff4f3b5d0e32eff8b317e017a185b |
| office3d/office3d_layout.js | 77 / 180 | 764d1723ef52ae4df8f15b1647f1bfa94c1e5167a9462798b0a751bfa2a8b98e |
| scripts/office3d_d205_test.py | 135 / 200 | d510672b91129403c783a440d6105d5106250f1d2d3e4916e970368790086d52 |
| superagent/04_docs_memory_context/qa_reports/D-205.json | 16 / 32 | 6c9432b30faa4fda19a4e31d4541f328738aee27c589d473bc052e7ab004ef86 |

## TRAP ve sınırlar

T1–T6 yalnız onaylı dosyalar, 8 ölçütlü öz değerlendirme 36/40, D-139 doğrulayıcısı kimlik ikamesiyle eşit. Bağımsız verify kaydı oluşturulmadı. Yerel aday commit yetkisi kullanıcıdan.
T7–T11 yalnız test günlüğünde emit, Bridge GET, mevcut testler ve yerel ölçüm kayıtları. T12–T16 mevcut yerel modeller, CDN veya yeni ürün bağımlılığı yok. Kontrol ve kimlik bilgisi akışı korunuyor.

- [CAPABILITY_GAP: yerel_varliklar] Özel sahne için operatörün yerel dosyaları gerekir. GitHub Actions varlıkları içermez.
- [CAPABILITY_GAP: gorsel_inceleme] Chrome sahne ve olay ölçümü yapıldı. Ekran görüntüleri elle incelenmedi.
- [CAPABILITY_GAP: bagimsiz_inceleme] Bağımsız inceleme yapılmadı. Uzak CI ve korunan yolların inceleme sonuçları PR üzerinden izlenir.
