# D-259 raporu — ofisi önceki sürüme döndürme

Taban `a0370d30db274c24d509c0ef4bef2a92e7332cbe`. Bütün ölçümler yerel Linux'tadır; CI kanıtı değildir. Windows `UNVERIFIED`.

## Sonuç
`python scripts\ofis_guncelle.py --geri` ofisi kayıtlı önceki sürüme, `--guncele-don` güncel sürüme geçirir. `master` oynamaz. Engel varsa hiçbir şey değişmez ve çıkış 1 olur.

## Testler
- `ofis_guncelle.py --self-test`: 36/36 (P-2 ve P-4 sonrası 41/41, en alttaki bölüm). Var olan 24 test değişmedi; 12 yeni test (R1-R11, R9 iki parça).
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
| `scripts/ofis_guncelle.py` | 524 | `ba9d4c6fad7b60872ac2c40f67fc7d47f1d33c60f2ab215f4ddf584d0d3f1c4c` |
| `scripts/office_verifier_d259.ps1` | 121 | `60f6880a52c4ec9c3d6eb0b34c92065b7742564e0dc8eb44ec55cf355270c114` |
| `superagent/03_briefs/D-259_BRIEF.md` | 93 | `a9755cb5529bac64f964bc6b27d289a321a318c3b28064d21ffff87676d40896` |
| `superagent/03_briefs/D-259_allowlist.json` | 43 | `b75765f3f26716144033a0612e345fca9235da6995e449f87289c71ff874ff48` |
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

## Kapanıştan sonra: canlı prova bulguları P-2 ve P-4 (taban `c35ec30`)
Bu bölümdeki değişiklik için delta inceleme YAPILMADI. Ölçümler Linux'tadır; Windows `UNVERIFIED`.

**P-2 düzeltildi.** `--geri`, bitişi doğrulanmamış ya da durumu okunamayan kart varken hiçbir şeyi değiştirmeden çıkış 1 verir ve nedeni yazar. Kart durumunu `office_pilot.locked()` okur; ayrıştırma kopyalanmadı.

| Durum | `--geri` | `--guncele-don` |
|---|---|---|
| Kart gönderiliyor, çalışıyor ya da bitişi belirsiz | Durur | Geçer |
| Sonucu gelmiş ya da kapatılmış kart | Geçer | Geçer |
| Günlük bozuk, kilitli ya da silinmiş ama görev kaydı duruyor | Durur | Geçer |
| Pilot ayarı, klasörü ya da günlüğü hiç yok | Geçer, dosya oluşturmaz | Geçer |

- `--guncele-don` engellenmedi: engel, operatörü kapanış kapısı daha zayıf olan eski sürümde tutardı.
- Günlük bayt olarak değişmez. `office_pilot` kilit almak için dosyayı okuma-yazma kipinde açar, ama bu yolda yazmaz. Yazabilen tek adım olan eşitleme kapatılır.
- Kilit başka süreçte takılıysa komut 120 saniye bekler, sonra durur (ölçüldü: 120,2 sn).
- **Bedeli:** Güncel sürüm kartı kapatamayacak kadar bozuksa `--geri` de çalışmaz. Atlatma anahtarı eklenmedi; karar operatöründür.

**P-4: yalnız metin eklendi.** Açılışın yeni `stable`'a geçmesi normal güncellemedir. `--guncele-don` bunu ve bu sürümde kalmanın yolunu önceden yazar. Yan etki: açılış güncellemesinden sonra kayıtlı önceki sürüm değişir; `--geri` artık ilk dönülen sürüme değil, `--guncele-don` ile dönülen sürüme gider. Ekran bunu da yazar.

**Testler**
- Self-test 41/41: eski 36 test değişmedi, R12-R16 eklendi.
- Eski `gecis()` ile R12, R13 ve R16 düşer. R14 ve R15 düşmez; aşırı engellemeye karşı korumadır.
- Yeni koddaki 7 denetim tek tek bozuldu, 7'si de yakalandı.
- 40 sıralı ve dörderli paralel 60 koşunun 100'ü de geçti.
- Kod #114'ün ucundaki (`31e03e5`) `tools/` ve `scripts/` ile de 41/41 geçti.
- Gerçek kod ağacının klonunda komut satırıyla gidiş dönüş denendi: açık kartta durdu, kart kapatılınca geçti ve döndü.
- `guncelle()` değişmedi.

**Limit:** `ofis_guncelle.py` 420'den 520'ye çıktı (dosya 495 satır).

**DECISION_LOG önerisi (uygulanmadı):** var olan D-259 satırında `self-test 24 -> 36` yerine şu yazılsın:
`acik ya da okunamayan gorev karti varken --geri gecmez, --guncele-don gecer (P-2) · --guncele-don acilistaki yeni surumu onceden yazar (P-4) · self-test 24 -> 41`. Delta inceleme sonucu da eklenmeli.

## Kapanış: ek delta inceleme (deepseek, `175a0af`: yüksek 0, orta 1, düşük 5)
- O-1 kabul: kart kontrolü ile `git switch` arasında kısa bir aralık vardır. Kartı ofis servisleri açar ve komut portlar açıkken durur; yarış için ofisin tam o aralıkta başlatılması gerekir. Komut sürerken `OFIS_AC` çalıştırılmamalıdır.
- D-1, D-2, D-3 kabul: ürün davranışı güvenli yönde durur.
- D-4 bulgu değil: `ci_verify.sh:38` ve `ci_verify.ps1:49` bu self-test'i koşar; `tools/office_view.py` vardır.
- D-5 beyan: sonucu gelmiş, kararı bekleyen kart `--geri`'yi engellemez ve eski sürümde eski kurallarla kapanır.
- Açık operatör kararı: güncel sürüm kartı kapatamayacak kadar bozulursa `--geri` de durur; atlatma anahtarı yoktur.

## Windows CI düzeltmesi (2026-12-25)
- İlk windows koşusunda R1 ve R3 düştü (39/41): test `a = 1\n` baytını bekliyordu, Windows'ta git dosyayı CRLF ile yazdı. Linux'ta `core.autocrlf=true` ile aynı iki hata üretildi.
- Yalnız R1 ve R3 karşılaştırması satır sonunu eşitler; ürün kodu değişmedi. `core.autocrlf` açık ve kapalıyken 41/41.
- Bilinen açık yarış: `OFIS_AC` güncelleme indirirken `--geri` çalışırsa yeni sürüm ayrık HEAD'e yazılır ve `--guncele-don` durur; çıkış `git switch master`. Düzeltme `guncelle()` ister, bu kararın kapsamı dışındadır.

## Ayırma: D-260 olmadan tek başına PR (2026-12-25)
PR #119 dalı D-260'ın kodunu da taşıyordu. Bu dal güncel `master` (`3913d591`) üstünde yalnız D-259 dosyalarını taşır; `scripts/ofis_guncelle.py` `bb376c1`'de PR #119 ucuyla (`04eaf4b`) bayt-aynıydı. Self-test D-260 olmadan 41/41 (Linux). `175a0af` incelemesinden sonraki tek kod farkı iki testin CRLF kabul etmesidir (R1, R3).

İnceleme (deepseek, `bb376c1`): yüksek 0, orta 2, düşük 5. O-2 kabul: kart denetiminden sonra ofis portu, git kilidi ve sürüm bilgisi yeniden ölçülür (R17). O-1 reddedildi: `sync.pull` yalnız `AGENT_OS_PILOT_SYNC=1` iken çalışır (`office_pilot_sync.py:18-19,73-74`), alt süreçten çıkarılır; R18 bunu sabitler. Düşükler kabul edilen sınırdır. Kalan yarış: ölçüm ile `git switch` arasındaki kısa an. Self-test 41 -> 43; dört mutasyon yakalandı. Limit 520 -> 545, dosya 524 satır.
Delta inceleme (deepseek, `3047a8a`): yüksek 0, orta 0, düşük 8. N-D3 ve N-D4 kabul edilen kısa yarıştır; diğer gap'ler (`eski_surumde_acilan_kart`, `elle_gecis`, `tek_adim`) BRIEF'tedir.
