# D-254 RAPOR — karttan operatör onaylı "Durdur"

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır; bağımsız inceleme (yüksek 0, orta 3, düşük 6) ve gerçek tarayıcı denemesinin iki bulgusu `D-254-ek.patch` ile işlendi. Verify kaydı ve merge YAPILMADI. Ek için delta inceleme yapıldı (aşağıda); CI bu PR'da ölçülür, gerçek tarayıcıda yineleme YAPILMADI. Gerçek DELETE gönderilmedi, gerçek oturum sonlandırılmadı.
Taban: `master` `4976c7efdf8b45bbd1d320776603363196b25ee8` + D-257 yaması ve eki (merge edilmedi). D-257 değişirse konsol yeniden ölçülür.

## Ölçümler (Linux, sahte sağlayıcı)
| Test | Sonuç |
|---|---|
| `test_pilot_durdur` (yeni, R1-R21) | 23/23, üç kez üst üste; ekten önceki modülde R17-R21 düşüyor |
| `office3d_d254_test` (yeni, J1-J5) | 51/51; ekten önceki konsolda 10 denetim düşüyor, çıkış 1 |
| `test_office_pilot`, `test_pilot_genel`, `test_pilot_inceleme`, `test_pilot_kurtarma`, `test_pairing_store` | 42, 42, 16, 30, 23; hepsi geçti, dosyalar değişmedi |
| `office_control`, CORS | 62 OK, çıkış 0 |
| `office3d_d213`, `d223`, `d248`, `d257` | 57, 18, 39, 42; hepsi geçti |
| `scripts/ci_verify.sh` | Tek FAIL: "calisma agaci temiz"; yama commit edilmediği için beklenir. Kapı adımının PASS'i anlamlı değildir: HEAD ile master aynı |

Ek modülüne bilerek konan 19 hatanın 18'i yakalandı. Kaçan biri ekrana yansımıyor: `yazilamadi` yalnız bekleyen kartta gösterildiği için iç değerin fazladan doğru olması sonucu değiştirmez.
Yarış testi: gerçek `surdur` ile 40 eşzamanlı deneme, her birinde tek bitiş satırı ve en çok bir DELETE.

## Ölçülmeyenler
- Windows (testler, PowerShell verifier'ı, 25 dk sınırındaki süre) ve gerçek tarayıcı.
- Gerçek sağlayıcı: DELETE yanıtı, sonlanan oturumun `status` değeri, anahtarın yetkisi, `devin-` önekli DELETE. GET artık canlıda çalışan `api()` biçimini kullanıyor.
- PR karar kapısı ve `-DryRun`: commit gerekir. İnceleme kaydı ve raporu eklenene kadar ikisi de kırmızı kalır.
- Gerçek eşitleme (yalnız sahte işlevlerle denendi).

## Brief (3. sürüm) ile kod arasındaki farklar
| Konu | Yer | Ne yapıldı |
|---|---|---|
| Kopmada kart silinir, sonra geri gelmez (K-17, §3) | `office3d_console.js` `suspendPilot`, `resumePilot` | D-257 ile artık doğru değil; tablo güncellendi, D-257 davranışına dokunulmadı |
| `ci_regression` satırı 16 | `scripts/ci_regression.txt` | 23: R6 ve R9 ikişer test, R17-R21 yeni |
| Limitler | allowlist | Modül 300, Python testi 630, konsol testi 190, brief 450; gerekçe brief LIMIT bölümünde, test silinmedi |
| `office_control.py` 12 ekleme, 3 silme | `run_intent`, `do_POST` | 762 satır |
| `ci_verify.sh` limiti 85 | allowlist | 90 (görev talimatı) |
| `D-254_PRE_REVIEW.md` ve CI'da zaten koşan iki test | allowlist | Çıkarıldı (görev talimatı) |
| Brief'in tanımlamadığı sekiz nokta | brief §9, N-1..N-8 | Kodda seçilen davranış yazıldı; inceleyicinin bakması gerekir |

## Ek: bulgu sonuçları
Karar ve gerekçeler brief §10'dadır. Mevcut testlerde değişen beklentiler (hepsi istenen davranış değişikliğinden):
- R4: 429 artık `ulasilamadi`/`belirsiz` değil `hiz_siniri`.
- R15: beyanlı kapanış `durdur-beyan-` vaka numarası taşır. "Onay beyana bağlıdır" denetimi, 400 yerine yine 409'u ölçmesi için olağan vaka numarasıyla kurulur.
- Sahte sağlayıcı GET'te öneksiz kimliği kabul eder; hangi biçimin gönderildiğini R19 birebir ölçer.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 290/300 | `d076e3ba273d92f42cd9ef7fada99acd535c1bbab31b641f0073d73122ea886f` |
| `tools/test_pilot_durdur.py` | 605/630 | `ff220f664f4c52fe95bfcbb349534b4ce2bc533434c2338c979417d156db636c` |
| `tools/office_control.py` | 762/775 | `1525f5e65230ad9bc2e911c2340f5c3cf4b69179b9e9b607bcd855e51bb577df` |
| `office3d/office3d_console.js` | 754/760 | `733a5a29e2e17c5ef2b311e4dab72f0549d90644283bba0824e779407c5f23be` |
| `scripts/office3d_d254_test.mjs` | 177/190 | `6601f0f111c7afd7c26b5900d41d096b1d8be250c631bea93986cd69d97893a0` |
| `scripts/ci_verify.sh` | 84/90 | `1488a241af9a65b872b939906aaf53c2a1e43ddc426e5e92f43e17ccd6a75f27` |
| `scripts/ci_regression.txt` | 32/36 | `a726da11974a5a10c5f5dedb449a2d3f9cc1158d5d23148e4b164ae779ad9bf0` |
| `scripts/ci_protected_paths.txt` | 45/50 | `a0975d37aa0e8179ee6bf2a8a447d3b2112a3a3a0f7bac1ab61f7bc45e019bb4` |
| `scripts/office_verifier_d254.ps1` | 121/135 | `48f262c5c4d6127cf74d7506a5ecd6fb3bd799814ba64d3b59148ccdf732ce90` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 123/130 | `dada01a2cb1612afd4eec0656b77b8bed8eba7d25fc6a01d82c7ed3181e8e8cc` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-254** | 2026-12-24 · karttan operator onayli "Durdur": oturumu bilinen `IN_PROGRESS` veya belirsiz `ON_HOLD` kartin saglayici oturumu tek DELETE ile sonlandirilir; yalniz GET'te gorulen `exit`/`error` "durduruldu" sayilir; kart otomatik KAPANMAZ (operator karari), bitisi gorulmeyen kart operator beyani olmadan kapatilamaz; POST yok, journal semasi degismedi · `office3d_d213_test` CI'ya baglandi · LIMIT SUPERSESSION: office3d_console 650->760, office_control 760->775, ci_verify.sh 80->90, ci_regression 35->36, ci_protected_paths 45->50, D-210_PILOT 100->130 (etkilenen allowlist'ler brief LIMIT bolumunde) · acik: gercek saglayicida bitis degeri, Windows ve tarayici denemesi · bagimsiz inceleme: <SONUC> |
```

## TRAP raporu
T1: `office_pilot.py` ve `evaluate` değişmedi. T4: `exit` varsayımı ve süreler ölçüm gibi yazılmadı. T5: konsolda 6 satır pay kaldı; D-255 planladığı 6 satırı eklerse pay biter. T6: verify kaydı yazılmadı, Linux sonucu PASS sayılmadı. T7: gerçek oturum sonlandırılmadı. T9: mevcut test dosyaları değişmedi.

## Açık gap'ler
Brief'teki gap listesi geçerlidir. Yeni: `[CAPABILITY_GAP: onekli_delete_olculmedi]`, `[CAPABILITY_GAP: onay_penceresi_diger_dugmeler]`. Kapanan: `kart_silinince_ilerleme_yok`.

## Kapanış: delta inceleme (deepseek, `f2065eb`: yüksek 0, orta 2, düşük 5)
- O-1, O-2 reddedildi: `onceki_surec` yalnız `card_for` ile günlükten kurulmuş kart için çalışır. `card_for` ve `events` aynı `journal()` dosyasını kilit altında okur; dosya yalnız eklenir. Kart varsa olayı da vardır, bu yüzden `ILK[task]` hatası ve her yoklamada yeniden okuma oluşmaz. Günlük elle kesilirse kart da kaybolur ve 503 doğru davranıştır.
- D-1: inceleyici de pratikte ulaşılamaz diyor; sonuç kapalı kalma yönündedir.
- D-2 kabul: `durdur-beyan-GEN-02` numarası `GEN-0` kapanışında da geçer (ölçüldü). Kapanış kapısını açmaz; kapıyı `bitis` beyanı açar, numara yalnız kayıttaki etikettir.
- D-3 kabul: en çok 1,5 sn, dolan onay yeniden istenir. D-4: damga biçimi `stream._now` ile sabittir. D-5: yazım farkı; `sonuc_hazir` metni yazılamadığını zaten söyler.

## Kapanış: ikinci delta (deepseek, `161fd69`: yüksek 0, orta 2, düşük 3)
D-258 (PR #112) ile birleştirme için yapıldı; ürün kodu `f2065eb` ile aynıdır. `D-210_PILOT.md` limiti 130'dan 150'ye çıktı.
- İnceleyici özetinde orta 2 yazıyor, gövdede tek orta bulgu (O-1) var; kayıt özet sayısını taşır.
- O-1 kabul edilen sınır: kılavuzun D-252 bölümü `builder_stopped` kartını "kapat" diye anlatır, bitişi görülmeyen kartta 409'un nedeni aynı dosyanın durdurma bölümü 3. adımındadır. Ekran da doğru düğmeyi gösterir. Çapraz atıf sonraki kılavuz değişikliğinde eklenir.
- O-2 önceki turda kabul edildi. O-3, DECISION_LOG'a eklenen "D-254 delta" satırıyla kapandı. O-5 izlenir.

## Kapanıştan sonra: windows işi 25 dakika sınırında iptal oldu
`358eb9b` üzerinde `windows` işi (job 159484065179) 25 dakikada iptal edildi; o ana kadar yazılan satırlarda FAIL yok. Son yazılan satırdan sonra karar verifier'ı (`-DryRun`) koşuyordu. `test_pilot_kurtarma` (137 sn) ve `test_pilot_durdur` (138 sn) aynı işte `ci_regression.txt` üzerinden zaten bir kez koşmuştu; allowlist `tests` listesi ikisini ikinci kez koşturuyordu. İkisi bu listeden çıkarıldı. Testler ve `ci_regression.txt` tabanları (30 ve 23) değişmedi; `ubuntu` işi asgari sayıyı, `windows` işi çıkış kodunu denetlemeyi sürdürür. Süre sınırı (25 dk) değişmedi. Yeni süre UNVERIFIED, CI ölçecek.
Bu değişikliğin delta incelemesi (`1e60c59`): yüksek 0, orta 0, düşük 1. Düşük bulgu, `ci_regression.txt` tabanının ileride düşürülebilmesiyle ilgilidir; bu PR tabanı değiştirmez. Önceki turun iki orta bulgusu (kılavuzdaki eski "kapat" metni, beyan önekinin gevşekliği) açık kalır.
