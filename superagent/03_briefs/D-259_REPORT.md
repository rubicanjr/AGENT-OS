# D-259 raporu — ofisi önceki sürüme döndürme

Taban `a0370d30db274c24d509c0ef4bef2a92e7332cbe`. Bütün ölçümler yerel Linux'tadır; CI kanıtı değildir. Windows `UNVERIFIED`.

## Sonuç
`python scripts\ofis_guncelle.py --geri` ofisi kayıtlı önceki sürüme, `--guncele-don` güncel sürüme geçirir. `master` oynamaz. Engel varsa hiçbir şey değişmez ve çıkış 1 olur.

## Testler
- `ofis_guncelle.py --self-test`: 35/35. Var olan 24 test değişmedi; 11 yeni test (R1-R10, R9 iki parça).
- Yeni testler eski ürün koduyla: 10/11 düşüyor. R4 (günlük aynı kalır) düşmez, çünkü eski kod hiçbir işlem yapmaz.
- Yeni koddaki 9 denetim tek tek bozuldu; 9'unu da testler yakaladı.

## Geçiş yarıda kesilirse ne kalır
3.000 dosyalık geçici depoda `git switch`, her yönde 40 farklı anda zorla sonlandırıldı. Ayrıca `HEAD` yazılırken birer kez sonlandırıldı.

| Kesilme anı | `--geri` | `--guncele-don` | Kalan durum |
|---|---|---|---|
| Dosyalar yazılırken | 36/40 | 31/40 | `index.lock` kalır, `HEAD` ve index eski, dosyalar çoğunlukla karışık |
| Başlamadan ya da bittikten sonra | 4/40 | 9/40 | Tutarlı; komutlar normal çalışır |
| `HEAD` yazılırken | 1/1 | 1/1 | `HEAD.lock` kalır, dosyalar ve index hedefte, `HEAD` eski |

`master` hiçbir denemede değişmedi. Yarım kalan 69 durumun 69'unda iki komut da çıkış 1 verdi. Yarım durumda ofis açılmamalıdır; onarım bu kararda yoktur.

## İnceleyici baksın
1. **İlk kullanım:** D-259'dan önceki sürüme dönülünce orada `--guncele-don` yoktur. Ekran bu durumda `git switch master` yazar (R1).
2. **Bugünkü yarım güncelleme:** 24.12.2026 16:11'de güncellemeyi çalıştıran komut dışarıdan sonlandırıldı; 60 saniyelik sınır nedeni değildir. Yine de `git()` işlevi `guncelle()` içindeki `merge --ff-only`'yi 60 saniyede sonlandırır ve yavaş diskte aynı yarım durumu yaratabilir. `guncelle()` kapsam dışı olduğu için değiştirilmedi. Yeni geçişin sınırı 900 saniyedir.
3. Brief'teki limit 390'dan 420'ye çıktı; nedeni R10.

## Dosyalar
| Dosya | Satır | SHA256 |
|---|---|---|
| `scripts/ofis_guncelle.py` | 405 | `3b61156a30de6986705332edcde861b93ae75b2f2cfd2d0ac959c9d1a09dd7e6` |
| `scripts/office_verifier_d259.ps1` | 121 | `60f6880a52c4ec9c3d6eb0b34c92065b7742564e0dc8eb44ec55cf355270c114` |
| `superagent/03_briefs/D-259_BRIEF.md` | 82 | `a775c67c618be108c31bb52063d54bb62c90176f6baaa81bf26b5c84018cf777` |
| `superagent/03_briefs/D-259_allowlist.json` | 43 | `cb479515c5915205a9bfe7e60d92002fce9faa7c74e484053421a7df6a440aed` |
| `superagent/04_docs_memory_context/qa_reports/D-259.json` | 12 | `4f8b8ea1f8e5839b9fa80f5caccd2591f47643649afa53ed7bbfca32f1448192` |

Raporun kendi SHA256 değeri yazılmadı.

## Gaps
- `[CAPABILITY_GAP: windows_canli]` Windows'ta geçiş, kilit ve kesinti davranışı ölçülmedi.
- `[CAPABILITY_GAP: eski_surum_gunluk_uyumu]` Eski kodun yeni günlüğü okuduğu ölçülmedi.
- `[CAPABILITY_GAP: yarim_durum_onarimi]` Onarım komutu yok.
- Bağımsız inceleme YAPILMADI. Korunan yol olduğu için PR kapısı inceleme kaydı gelene kadar kırmızı kalır.

## DECISION_LOG satır önerisi (yamada yok)
| **D-259** | 2026-12-24 · ofisi onceki surume dondurme: `ofis_guncelle.py --geri` ayrik HEAD ile `refs/ofis/onceki`ye, `--guncele-don` `master`a gecer; `master` oynamaz, `reset --hard` yok · git kilidi, bitmemis islem ya da HEAD'den farkli index varsa hicbir sey degismez, cikis 1 · kilit silme ve onarim YOK · self-test 24 -> 35 · Windows `UNVERIFIED` |

## TRAP raporu
T1 donmuş dosyaya yazılmadı · T4 ölçülmeyenler işaretli · T5 limit payı bırakıldı · T6 verify kaydı yok. Commit, push, PR, merge, verify ve denetim yapılmadı.
