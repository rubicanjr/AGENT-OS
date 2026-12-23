# D-248 REPORT — GLB karaktere calisma aninda iskelet (yalniz BUILDER)

## Gercek Durum (kanita bagli)
- BUILDER modeli bellekte kurulan iskeletle yurur, oturur, klavye kullanir ve kalkar. Diger dort rol rijit kalir.
- Uygun olmayan modelde sahne degismeden bugunku rijit davranis surer.
- Kullanicinin gercek GLB'si bulut makinede (Chrome) `5f745c8` ile gozle denendi: dort evre calisti.
- Operatorun gorsel kabulu ve gercek Windows masaustu denemesi YOK: `UNVERIFIED`. Yol haritasi madde 5 bu PR ile kapanmaz.

## Degisen dosyalar
| Yol | Satir | SHA256 |
|---|---|---|
| `office3d/office3d_layout.js` | 297 | `11a013b8fd89ce79c32aa4f123934d19e3e84366e81dbb271d105dda5cc76173` |
| `office3d/office3d.js` | 315 | `4b42473ea8bf3e01bbe58cb2b8e2bbfd966d385f395b6c673a419d24415110eb` |
| `scripts/office3d_d248_test.mjs` | 148 | `983a14489deaa4d2a05917fda32780fdd8868b49cdadd6984d0698ba1739589d` |
| `scripts/ci_verify.sh` | 79 | `709c1f9af779684ebfacba34fbfc45e288f109da9e41e3fc26d837f7a11b97f7` |
| `scripts/office_verifier_d248.ps1` | 121 | `790ddd46102a45e9e1de006c841dd6b9e5f4eceb78c5a2573f183fcfdb1dec0e` |
| `superagent/03_briefs/D-248_BRIEF.md` | 98 | `a2a108079708ff34f76ad10af1c5ce3139fb5b5b0ad72f13b33b7776abd02d8d` |
| `superagent/03_briefs/D-248_allowlist.json` | 54 | `2419e6485db20e4c6fb5c6dd188643a92adf49270483af8442152759397fffdd` |
| `superagent/03_briefs/D-248_PRE_REVIEW.md` | 115 | `3b7dc8866e578a7de0309ed35b637765967799ec8967265991f9ff8d7fa7251f` |

## Self-test (yerel, linux)
`office3d_d248_test.mjs` 39/39; D-223, D-213 ve A* testleri `ci_verify.sh` icinde gecti. Mevcut testler degistirilmedi.

## Inceleme zinciri (deepseek)
- On-inceleme uygulamadan ONCE: `D-248_PRE_REVIEW.md`.
- r1 (`0a2ff1e`): yuksek 0, orta 2, dusuk 4. O-1, O-2, D-4 kodda; D-1, D-2, D-3 beyanla kapandi.
- r2 delta (`5f745c8`): yuksek 0, orta 1, dusuk 2. Inceleme ortaminda `node` yoktu, bulgular kaynak okumasidir.
  - O-3 (grup donusumu iki kez uygulanir) OLCUMLE REDDEDILDI: `SkinnedMesh` varsayilan `attached` kipinde
    `updateMatrixWorld` her karede `bindMatrixInverse = inverse(matrixWorld)` yazar, grup donusumu bir kez kalir.
    Grup (3, 0.5, -7) otelendi, 1.1 rad donduruldu, 1.3 olceklendi; shader formuluyle 646 noktada beklenen konumdan
    azami sapma: dinlenme 4.4e-7 m, calisma pozu 4.6e-7 m. Olcum betigi gecicidir, repoya girmedi.
  - D-5 KABUL: `posePrev` duzeltmesi yalniz iskeletli rolde; `office3d_anim.js` donmus, diger rollerde hata surer.
  - D-6 KABUL: klavye sahneye eklenir, masaya aittir. `loadLayout` sayfa basina bir kez cagrilir (`office3d.js:194`).

## Gorunen kusurlar (gercek model)
Omuz ve kol kumasinda kabariklik; parmaklar oynamaz.

## Gaps
- [CAPABILITY_GAP: gercek_glb_bulutta_yok] — CI yalniz sentetik modelle olcer.
- [CAPABILITY_GAP: izometrik_hareket_yok], [CAPABILITY_GAP: parmak_animasyonu_yok] — brief'te beyanli.
- R1-R9 yalniz ubuntu isinde kosar.

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 olculmeyen sayi yok · T6 verify kaydi yazilmadi; PASS yalniz CI ile.
Commit yalniz karar dalinda; merge, verify kaydi ve denetim yapilmadi.
