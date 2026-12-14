# D-206 · Sağlık alanları ve teşhis

## Kapsam

Taban 49b4f43bfbfca4421808838be5e100e8509b7e27. Ürün ve test farkı cc2fba04dca29fd7e159784ad71a3d00b1cceebd ile birebir eşit. PR #55 ile gelen HTTP okuyucusu kullanılıyor. Önceki D-204 kayıtları kendi sürümlerine ait.

Bridge için boşluklardan ibaret journal ve negatif events, Control için aralık dışı port ve pozitif tamsayı olmayan kinds DEGRADED üretir. events=0 ve kinds=1 geçerlidir. Şema uyuşmazlığında detay yalnız portu içerir.

## Yerel test kanıtı

- Windows üzerinde iki Git sürümüne aynı H66–H74 işlevi uygulandı. Master 3/9 verdi. H67, H68, H70, H71, H73 ve H74 başarısız oldu. cc2fba0 ile 9/9 sağlandı.
- Windows temiz kopya ve Linux üzerinde python -B tools/office_health.py --self-test sonucu 74/74, çıkış 0. Windows kopyasındaki sağlık dosyası cc2fba0 ile aynı.
- D-139 doğrulayıcısı yalnız karar kimliği değiştirilerek karşılaştırıldı. Git içeriği eşit.

## Git içerikleri

| Yol | Satır / limit | SHA256 |
| --- | --- | --- |
| superagent/03_briefs/D-206_BRIEF.md | 48 / 60 | 7c327471179de89824f0e132f33b1f60e64133c25d9f64eb14c03da1cbff060c |
| superagent/03_briefs/D-206_allowlist.json | 41 / 55 | b941179eb20d0db8f38adacdb956fbcd6a72461b624083476b9a8112b301f812 |
| superagent/00_charter/DECISION_LOG.md | 282 / 320 | af7704c6202d610e585463c80b0b69c86c787a15e83d53263365892ab767fe6d |
| scripts/office_verifier_d206.ps1 | 113 / 120 | 2510f1e41672106406cdf007ae9aceedc86880f11daaee1b8e7024ee2c59d85c |
| tools/office_health.py | 555 / 565 | 6018c87fbda1a4461670da4a7dadef2d2aad94d42811f69d982264a5f6b7097f |
| superagent/04_docs_memory_context/qa_reports/D-206.json | 16 / 24 | 65b32f20538b83b6f55856b69e6845e1011d500808801f78f5d746a3f7c91ce2 |

Raporun kendi özeti tabloya dahil edilmedi.

## TRAP ve sınırlar

T1–T6 kapanışla birlikte yedi yol, tüm limitlerde pay, QA 36/40 öz değerlendirme. T7–T11 mevcut testler ile bellek içi örnekler birlikte çalıştı. T12–T16 yeni bağımlılık veya harici aktarım yok. H74 ham veri denetimini içerir.

[CAPABILITY_GAP: bagimsiz_inceleme] Uygulama öncesi bağımsız ikinci göz incelemesi yapılmadı. İlk kapanış satırı D-206 CLOSED_WITH_GAPS olarak korundu.

14 Aralık 2026'da operatör Rubi, PR #57'nin `ef901cac8279a79468def896e3d6d4051e2b6d3c` adayına ait inceleme kanıtlarını değerlendirdi ve değişikliği kabul etti. Karar defterindeki ek satır bu operatör kabulünü kaydeder.
