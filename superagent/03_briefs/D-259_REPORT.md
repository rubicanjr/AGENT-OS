# D-259 raporu — ofisi önceki sürüme döndürme

Taban `a0370d30db274c24d509c0ef4bef2a92e7332cbe`. Bütün ölçümler yerel Linux'tadır; CI kanıtı değildir. Windows `UNVERIFIED`.

## Sonuç
`python scripts\ofis_guncelle.py --geri` ofisi kayıtlı önceki sürüme, `--guncele-don` güncel sürüme geçirir. `master` oynamaz. Engel varsa hiçbir şey değişmez ve çıkış 1 olur.

## Testler
- `ofis_guncelle.py --self-test`: 36/36. Var olan 24 test değişmedi; 12 yeni test (R1-R11, R9 iki parça).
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
| `scripts/ofis_guncelle.py` | 415 | `3190fb87f5219dcaefeb8891dd4847c4ca4e06da6b936d0c20d65f097c2c395a` |
| `scripts/office_verifier_d259.ps1` | 121 | `60f6880a52c4ec9c3d6eb0b34c92065b7742564e0dc8eb44ec55cf355270c114` |
| `superagent/03_briefs/D-259_BRIEF.md` | 82 | `a775c67c618be108c31bb52063d54bb62c90176f6baaa81bf26b5c84018cf777` |
| `superagent/03_briefs/D-259_allowlist.json` | 43 | `cb479515c5915205a9bfe7e60d92002fce9faa7c74e484053421a7df6a440aed` |
| `superagent/04_docs_memory_context/qa_reports/D-259.json` | 12 | `4f8b8ea1f8e5839b9fa80f5caccd2591f47643649afa53ed7bbfca32f1448192` |

Raporun kendi SHA256 değeri yazılmadı.

## Gaps
- `[CAPABILITY_GAP: windows_canli]` Windows'ta geçiş, kilit ve kesinti davranışı ölçülmedi.
- `[CAPABILITY_GAP: eski_surum_gunluk_uyumu]` Eski kodun yeni günlüğü okuduğu ölçülmedi.
- `[CAPABILITY_GAP: yarim_durum_onarimi]` Onarım komutu yok.
- Bağımsız inceleme yapıldı (yüksek 0); aşağıda.

## DECISION_LOG satır önerisi (yamada yok)
| **D-259** | 2026-12-24 · ofisi onceki surume dondurme: `ofis_guncelle.py --geri` ayrik HEAD ile `refs/ofis/onceki`ye, `--guncele-don` `master`a gecer; `master` oynamaz, `reset --hard` yok · git kilidi, bitmemis islem ya da HEAD'den farkli index varsa hicbir sey degismez, cikis 1 · kilit silme ve onarim YOK · self-test 24 -> 36 · Windows `UNVERIFIED` |

## TRAP raporu
T1 donmuş dosyaya yazılmadı · T4 ölçülmeyenler işaretli · T5 limit payı bırakıldı · T6 verify kaydı yok. Commit, push, PR, merge, verify ve denetim yapılmadı.

## İlk bağımsız inceleme (deepseek, `075072a`: yüksek 0, orta 2, düşük 4)
- O-1 reddedildi: `office_events.jsonl` iki sürüm arasında farklı olamaz. `ci_gate.py:250` PR'da değişmesini engeller; dosya `master`'da en son 2026-11-22'de (`5225235`) değişti. Daha eski bir sürüme bu komutla dönülmez. Fark olsaydı git geçişi reddeder, dosya kaybı olmaz.
- O-2 düzeltildi: git hata döndürür ama sürüm değişmişse komut artık açık mesaj yazar (R11; düzeltme olmadan düşer).
- O-3 düzeltildi: `BISECT_LOG` ve `sequencer` da bitmemiş işlem sayılır.
- O-4 kabul edilen sınır: ofis yalnız sabit üç portla açılır (`ofis_servis.SERVISLER`).
- O-5 reddedildi: `ofis_guncelle --self-test` iki CI işinde zaten koşar; verifier listesine eklemek aynı testi ikinci kez koşar. O-6 beyan edilmiş sınır.

## Kapanış: delta inceleme (deepseek, `d16e096`: yüksek 0, orta 0, düşük 4)
- D1 kabul: SHA okunamazsa mesajda sürüm boş kalır, davranış güvenlidir.
- D2 kabul edilen sınır: `refs/ofis/onceki` silinmişse `--guncele-don` da reddeder; çıkış yolu `git switch master`. Bu ref'i yalnız güncelleme yazar.
- D3 önceki turda kabul edildi. D4 beklenen akış.
- Windows'taki gerçek gidiş dönüş ve eski sürümün yeni günlüğü okuması canlı denemede ölçülecek.

## Kapanıştan sonra: ara sıra düşen test düzeltildi
Birleşik ağaçta R6 ve R7 ara sıra düştü. Ölçülen neden: `iz()` `.git` altındaki bütün `*.lock` dosyalarını sayar; Git'in fetch sonrası arka plan bakımı `.git/objects/maintenance.lock` dosyasını kısa süre açar. Komutun kendisi doğru yanıt vermişti ve bu yola bakmaz. Test depolarında arka plan bakımı kapatıldı (`kur()`); ürün kodu değişmedi. Linux'ta dörderli paralel 120 koşunun 120'si 36/36.
Delta inceleme (`300d4f4`): yüksek 0, orta 0, düşük 2. İnceleyici 120 koşuyu tekrarlamadı; tek koşusu 36/36 geçti.
