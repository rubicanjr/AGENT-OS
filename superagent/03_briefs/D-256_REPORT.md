# D-256 REPORT — BUILDER yazarken gomlek kolunun bozulmasi

## Gercek Durum (kanita bagli)
- Sentetik modelde operatorun gordugu yelpaze ve dirsek kirigi yeniden uretildi, nedeni ayrildi ve duzeltildi.
- Gercek BUILDER modeliyle ana oturum olctu (asagida). Operatorun Windows'unda deneme `UNVERIFIED`.
- Windows masaustu denemesi YAPILMADI. Verify kaydi ve denetim yapilmadi.

## Degisen dosyalar
| Yol | Satir | SHA256 |
|---|---|---|
| `office3d/office3d_layout.js` | 342 | `a887300c43c35976d0e18903191dd822f106ab861ea198354238e01babe11479` |
| `scripts/office3d_d256_test.mjs` | 177 | `5f1284c99139fdbeab054e1fb1cfdc6c0cd083fe687ced0a45be6483fd46d7b6` |
| `scripts/ci_verify.sh` | 80 | `ecf552c723ee2b879da3546486b69f2c4aed762b19dce30db9720aa0a76a62b2` |
| `scripts/office_verifier_d256.ps1` | 121 | `339f4702288b790348f302f7afe78d61a8bd72b319ec63891d21db26a72a3165` |
| `superagent/03_briefs/D-256_BRIEF.md` | 90 | `67badcbf6c897d82c039004b48fbf22cbb0ceebb22fb3666af0091bd601dc0c9` |
| `superagent/03_briefs/D-256_allowlist.json` | 52 | `19780aef9b673d62df918d757f6916c16c1a75c3f35018f712b490a296ac99ac` |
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
