# D-223 RAPOR · Bacak döngüsü, kol rigi ve klavye kullanımı

## KAPSAM
Yürüme bacak döngüsü (anti-faz uyluk, savunma fazı diz kıvrımı, kalça iniş), omuz+dirsek kol rigi,
oturma/ayakta 0.4 sn poz blendi, IN_PROGRESS klavye pozu + vuruş salınımı, GLB bütün-gövde ofseti,
otururken hedef değişiminde önce ayağa kalkıp sonra yürüme (waitStand; roadmap 'kalkma' kriteri).
Yeni varlık/paket/CDN YOK. A*, hedef mantığı, masa/sandalye geometrisi değişmedi.

## DOSYALAR (yol | satır | SHA256 ilk16)
| Yol | Satır | SHA256 |
|---|---:|---|
| `office3d/office3d_anim.js` | 241 | `19ec8a067a85f8c5` |
| `office3d/office3d_assets.js` | 179 | `8839f04174ad5af5` |
| `scripts/office3d_d223_test.mjs` | 154 | `3f14f9168dd2c549` |
| `scripts/ci_verify.sh` | 75 | `8630bda350fe32d1` |
| `superagent/03_briefs/D-223_BRIEF.md` | 52 | `fdd4275ff6d3be60` |
| `superagent/03_briefs/D-223_allowlist.json` | 54 | `e20a7907897244ee` |
| `scripts/office_verifier_d223.ps1` | 113 | `3d8d27a53369f9ef` |

## OLCUMLER (builder, linux node v24)
- `node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs` -> exit 0, **18/18 PASS**
  (T1 anti-faz, T2 ayak y ∈ [0, 0.16] + yarım döngü temas <0.06, T3 klavye z/y/x bandı,
   T4 blend monoton 0.86->0.45, T5 determinizm birebir, T6 GLB ofset, T7 dinlenme pozu,
   T8 kalkış sırasında yer değiştirme yok + kalça yükselir + sonra yürüme)
- harness: **70 OK / 0 FAIL** (birebir) · astar: **33/33** · d213: **57 PASS**
- `python3 scripts/verifier_copy_check.py` -> COPY_CHECK PASS (esit_kopya=45)
- `bash scripts/ci_verify.sh` -> ubuntu eşdeğeri 67 OK; gate yalnız operatör kapanış kalemlerinde kırmızı (beklenen)
- FK ayarlaması: SWING_A=0.5, KNEE_A=0.7, HIP_BOB=0.03 sayısal taramayla (penetrasyon 0, temas her yarım döngü)
- Klavye FK: TYPE_SH=-0.96 (55°), TYPE_EL=-0.44 (25°) -> el z=0.521 (hedef 0.52), y=0.779 (klavye üstü 0.77)
- Görsel kanıt (VM Chrome + CDP, tick-adımlı senaryo): yürüme fazları, oturma blendi, klavye pozu
  kareleri + 31 kare animasyon webp PR açıklamasında. Senaryo sayfası repo dışı scratch (commit edilmedi).

## TRAP RAPORU
T1 kapsam: yalnız unfrozen yollar. T2 yetenek uydurma yok: GLB iskelet animasyonu gap olarak yazıldı.
T3 kanıt içeriden: yukarıdaki komut çıktıları. T4 fail-closed: bypass yok. T6 iterasyon 1 (+1 öz-inceleme düzeltmesi: waitStand).
T12 yeni varlık yok, lisans riski yok. T13 paket kurulmadı. T16 sır/token çıktısı yok.

## ACIK GAPLER
- [CAPABILITY_GAP: glb_iskelet_animasyonu_yok] GLB avatarlar skinsiz statik mesh (ölçüldü: skins=0, animations=[]);
  yalnız bütün-gövde y ofseti uygulanır. İskeletli model üretimi/edinimi ayrı karar.
- ci_verify.ps1 (windows) node testi koşmaz — ubuntu-only, mevcut astar deseniyle aynı.
- Görsel kanıt VM Chrome'da üretildi; Windows masaüstü tarayıcı doğrulaması operatör kabul turunda.

## BEYAN
commit bu raporla aynı dalda; verify/denetim/bağımsız review kaydı YAZILMADI (operatör/CI yetkisi).
Merge operatöründür. Korunan yol (office3d/**, scripts/**) -> bağımsız review kaydı gate'te zorunlu.
