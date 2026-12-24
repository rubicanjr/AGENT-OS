# D-256 REPORT — BUILDER yazarken gomlek kolunun bozulmasi

## Gercek Durum (kanita bagli)
- Sentetik modelde operatorun gordugu yelpaze ve dirsek kirigi yeniden uretildi, nedeni ayrildi ve duzeltildi.
- Gercek BUILDER modeliyle ana oturum olctu (asagida). Operatorun Windows'unda deneme `UNVERIFIED`.
- Windows masaustu denemesi YAPILMADI. Verify kaydi ve denetim yapilmadi.

## Degisen dosyalar
| Yol | Satir | SHA256 |
|---|---|---|
| `office3d/office3d_layout.js` | 343 | `fd4800a6f1475225e5ca8bfd0843c0751d8211d228eaeea0fb98a232c07b5176` |
| `scripts/office3d_d256_test.mjs` | 177 | `01e1bb05326845919ccb8fe0918e4f4d3b59117ec088d66d5d8e34f4c514296b` |
| `scripts/ci_verify.sh` | 80 | `ecf552c723ee2b879da3546486b69f2c4aed762b19dce30db9720aa0a76a62b2` |
| `scripts/office_verifier_d256.ps1` | 121 | `339f4702288b790348f302f7afe78d61a8bd72b319ec63891d21db26a72a3165` |
| `superagent/03_briefs/D-256_BRIEF.md` | 90 | `1e662e8007ca9be987eb6dfbbd8ec66fc7cf29d53bbe5434d7231aa5490796bd` |
| `superagent/03_briefs/D-256_allowlist.json` | 49 | `c76fd83f61ed4c12cabfc2549543b616a85ab17eb5f7ba0bc9a0127d79ef42f9` |
| `superagent/04_docs_memory_context/qa_reports/D-256.json` | 12 | `28bc31a43a314556c4d7db876ee83aa0c25474d7e0598eccf801ef0853f4dd04` |

## Olcum (taban -> yama, yazma pozu)
| Olcu | Gercege yakin | Bol kol | Dar aci |
|---|---|---|---|
| Kolda azami uzama (kat) | 4,77 -> 1,63 | 14,50 -> 1,83 | 4,55 -> 1,55 |
| Asgari kol kesiti (oran) | 0,53 -> 0,90 | 1,22 -> 0,90 | 0,54 -> 0,92 |
| Gomlekte %99,5 uzama (kat) | 4,12 -> 1,93 | 10,32 -> 1,88 | 4,66 -> 2,12 |
| Gomlekte azami uzama (kat) | 5,62 -> 3,01 | 14,50 -> 2,93 | 7,82 -> 4,31 |

Nedenlerin ayri ayri olcumu `D-256_BRIEF.md` KANIT bolumundedir.

## Gercek model olcumu (bulut Chrome, yazilim cizimi, tek kare yazma pozu)
Operatorun yerel BUILDER GLB'si, `serve.py` SHA256 denetiminden gecen dosya. Taban `70faf98`, 0,9-1,5 m yukseklikteki 37.577 kenar.
| Olcu | Taban | Yama |
|---|---|---|
| 3 kattan fazla uzayan kenar | %5,45 | %1,44 |
| 2 kattan fazla uzayan kenar | %8,95 | %4,10 |
| En cok uzayan kenar (2 mm'den uzun) | 15,75 kat | 11,77 kat |

Dort acidan goruntude yelpaze ve dirsek kirigi gitti, eller klavyede. En buyuk uzama koltuk altinda surer: sentetik K1 siniri (2 kat) gercek modelde tek tek kenarlar icin saglanmiyor.

## Self-test (yerel, linux; CI kaniti degildir)
- `office3d_d256_test.mjs`: yama 30/30; taban kodda 11 FAIL (K1, K2, K3, K8).
- `office3d_d248_test.mjs`: degismeden 39/39.

## Kalan kusurlar
- Koltuk altinda birkac kenar hala 3-4 kat uzar.
- Dirsekler hafif disa acik; indirmek on kolu masaya sokuyor.
- Bol kolda on kol kumasi masaya 0,9 cm girer (sinir 1 cm).
- Kalkarken eller klavyeden tek karede ayrilir (~0,6 m); tabanda da ayni.
- Parmaklar oynamaz.

## Gaps
- [CAPABILITY_GAP: gercek_glb_ci_yok], [CAPABILITY_GAP: parmak_animasyonu_yok]
- `DECISION_LOG.md` PR #109'da da degistigi icin yamada yok. PR'i acanin sona ekleyecegi satir:

| **D-256** | 2026-12-24 · BUILDER yazarken gomlek kolu yirtilmasi: kol siniri govde boslugundan bulunur, avuc donusu kol boyunca alti kemige yayilir, el hedefi +2 cm · `office3d_layout.js` limiti 310 -> 360 · sentetik modelde kol uzamasi 4,55-14,50 -> 1,55-1,83 kat · gercek GLB ve Windows `UNVERIFIED`; bagimsiz inceleme gerekir |

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 sentetik olcum acikca belirtildi · T5 limit payi 18 satir · T6 verify kaydi yok · T9 mevcut test degismedi · T13 yeni paket ve CDN yok.

## Inceleme sonrasi duzeltmeler (864c59f incelemesi: yuksek 0, orta 2, dusuk 5)
- O-1: SHA256 tablosu dosyalardan yeniden uretildi.
- O-2: K4, olculecek on kol kesiti yoksa artik FAIL verir.
- D-3: `sleeveEdges` sifir kol yuksekliginde acikca `null` doner.
- D-4: uretilmeyen `D-256_PRE_REVIEW.md` allowlist'ten cikti. D-5: brief ifadesi duzeltildi.
- D-1, D-2 acik (gorsel/okunurluk): donus ekseni yaklasik; davranis gercek modelde olculdu, degistirilmedi.

## Delta inceleme (deepseek): yuksek 0, orta 0, dusuk 5
- D-1, D-2: yaklasik eksen ve iki boyutlu uzaklik. Kabul; gercek modelde sonuc olculdu.
- D-6: node testi yalniz ubuntu isinde kosar. Kabul; D-248 ile ayni desen.
- D-7: kalkistaki el sicramasi raporlanir, esigi yok. Kabul; tabanda da vardi.
- D-8: gercek modelde tek tek kenarlar 11,77 kata kadar uzuyor (koltuk alti). KABUL EDILEN KUSUR; hedef butunuyle karsilanmadi.
