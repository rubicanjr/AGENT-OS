# D-223 RAPOR · Bacak döngüsü, kol rigi ve klavye kullanımı

## KAPSAM
Yürüme bacak döngüsü (anti-faz uyluk, savunma fazı diz kıvrımı, kalça iniş), omuz+dirsek kol rigi,
oturma/ayakta 0.4 sn poz blendi, IN_PROGRESS klavye pozu + vuruş salınımı, GLB bütün-gövde ofseti.
Yeni varlık/paket/CDN YOK. A*, hedef mantığı, masa/sandalye geometrisi değişmedi.

## DOSYALAR (yol | satır | SHA256 ilk16)
| Yol | Satır | SHA256 |
|---|---:|---|
| `office3d/office3d_anim.js` | 236 | `a0c911f2379131f0` |
| `office3d/office3d_assets.js` | 179 | `8839f04174ad5af5` |
| `scripts/office3d_d223_test.mjs` | 134 | `6b3a962b923acf63` |
| `scripts/ci_verify.sh` | 75 | `8630bda350fe32d1` |
| `superagent/03_briefs/D-223_BRIEF.md` | 52 | `fdd4275ff6d3be60` |
| `superagent/03_briefs/D-223_allowlist.json` | 54 | `539f11a3c3c05a42` |
| `scripts/office_verifier_d223.ps1` | 113 | `3d8d27a53369f9ef` |

## OLCUMLER (builder, linux node v24)
- `node --import ./scripts/_three_register.mjs scripts/office3d_d223_test.mjs` -> exit 0, **15/15 PASS**
  (T1 anti-faz, T2 ayak y ∈ [0, 0.16] + yarım döngü temas <0.06, T3 klavye z/y/x bandı,
   T4 blend monoton 0.86->0.45, T5 determinizm birebir, T6 GLB ofset değişken/≤0/durunca 0, T7 dinlenme pozu)
- harness: **70 OK / 0 FAIL** (değişiklik öncesi ile birebir) · astar: **33/33** · d213: **57 PASS**
- `python3 scripts/verifier_copy_check.py` -> COPY_CHECK PASS (esit_kopya=45)
- `bash scripts/ci_verify.sh` -> ubuntu eşdeğeri; sonuç CI run linkinde (rapor commit öncesi yazıldı)
- FK ayarlaması: SWING_A=0.5, KNEE_A=0.7, HIP_BOB=0.03 sayısal taramayla seçildi (penetrasyon 0, temas her yarım döngü)
- Klavye FK: TYPE_SH=-0.96 (55°), TYPE_EL=-0.44 (25°) -> el z=0.521 (hedef 0.52), y=0.779 (klavye üstü 0.77)

## TRAP RAPORU
T1 kapsam: yalnız unfrozen yollar. T2 yetenek uydurma yok: GLB iskelet animasyonu gap olarak yazıldı.
T3 kanıt içeriden: yukarıdaki komut çıktıları. T4 fail-closed: bypass yok. T6 iterasyon 1.
T12 yeni varlık yok, lisans riski yok. T13 paket kurulmadı. T16 sır/token çıktısı yok.

## ACIK GAPLER
- [CAPABILITY_GAP: glb_iskelet_animasyonu_yok] GLB avatarlar skinsiz statik mesh (ölçüldü: skins=0, animations=[]);
  yalnız bütün-gövde y ofseti uygulanır. İskeletli model üretimi/edinimi ayrı karar.
- [CAPABILITY_GAP: hareket_video_dogrulanmadi] Roadmap madde 5 kabulü video ile ayak/sandalye/klavye hizası ister;
  bu PR geometrik FK ölçümü sağlar, tarayıcı video kanıtı operatör kabul turunda.
- ci_verify.ps1 (windows) node testi koşmaz — ubuntu-only, mevcut astar deseniyle aynı.

## BEYAN
commit bu raporla aynı dalda; verify/denetim/bağımsız review kaydı YAZILMADI (operatör/CI yetkisi).
Merge operatöründür. Korunan yol (office3d/**) -> bağımsız review kaydı gate'te zorunlu.
