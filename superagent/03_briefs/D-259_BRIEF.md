# D-259 — Ofisi önceki sürüme döndürme komutu

Taban: `master` `a0370d30db274c24d509c0ef4bef2a92e7332cbe`. Kod yazıldı, commit edilmedi; ölçümler `D-259_REPORT.md` içindedir.

## KARAR ID
D-259 · `ofis_guncelle.py` içine geri dönüş ve ileri dönüş komutu.

## ROL
Devin ARCHITECT ve BUILDER. PR'ı ayrı oturum açar, merge operatöründür. Bağımsız inceleme zorunlu (`scripts/**` korunan yol).

## HEDEF
Kötü bir güncellemeden sonra ofis, kayıtlı önceki sürümle açılsın; istenince güncel sürüme dönsün. Madde 7'nin "geri alma" koşulu ve madde 8'in 6. ölçüsü bununla canlı ölçülür.

## KANIT
- Önceki sürüm `scripts/ofis_guncelle.py:137` içinde `refs/ofis/onceki` olarak saklanıyor; geri döndüren komut yok.
- Dal `master` değilse güncelleme zaten atlanıyor (`:87`).
- Geçici depoda denendi: `git switch --detach refs/ofis/onceki` eski dosyaları getirdi, güncelleme atlandı, `git switch master` aynı SHA'ya döndü; yerel değişmiş `office_events.jsonl` iki yönde de korundu. Deneme Linux'tadır; Windows `UNVERIFIED`.

- 2026-12-24'te operatör makinesinde `git merge --ff-only` yarıda kesildi (ana oturumun bildirimi): dosyalar ve index yeni, `HEAD` eski; `.git/HEAD.lock` ve `.git/refs/heads/master.lock` kaldı.

## TASARIM
- `--geri`: önceki sürüme ayrık HEAD ile geçer. `master` oynamaz, geçmiş yazılmaz, `reset --hard` kullanılmaz.
- `--guncele-don`: `master`'a geri geçer. Ağ kullanmaz.
- **Yarım durum:** Kilit dosyası, bitmemiş merge/rebase ya da `HEAD`'den farklı index varsa ikisi de önce bunu söyler ve çıkış 1 verir. Kilit silinmez, onarım yapılmaz. Denetim diğer her şeyden önce koşar.
- Geçişten sonra durum yeniden ölçülür; yarım kaldıysa "tamam" yazılmaz.
- Önceki sürümde bu komut yoksa ekrana dönüş için `git switch master` yazılır.
- İkisi de geçişten önce şunları denetler; biri sağlanmazsa hiçbir şey değişmez, çıkış 1:
  1. `refs/ofis/onceki` var ve `master`'ın atası.
  2. Güncellemedeki kurala göre çalışma ağacı temiz.
  3. Ofis portları kapalı (8765, 8767, 8899).
  4. Harf çakışması, güvensiz ad ve yerel dosyayı ezme denetimleri temiz (var olan işlevler).
- Ekrana eski ve yeni SHA ile sonraki adım yazılır. Komut servis başlatmaz veya kapatmaz.
- Günlük içeriği, `.d209-pilot` ve `%LOCALAPPDATA%\agent_os` dosyaları yazılmaz.

## DONDURULMUS
Allowlist dışındaki her dosya. Özellikle pilot, kontrol ve konsol dosyaları, `ofis_ac.ps1`, `ofis_servis.py`, `ci_verify.sh`.

## TRAP LISTESI
TRAP-T1 – TRAP-T6 geçerlidir. Ek: `--force`, `-f`, `reset`, `clean`, `checkout -- <dosya>` kullanılmaz.

## LIMIT + HEDEF
`ofis_guncelle.py` bugün 300 satır; limit 420, hedef 410. Taslaktaki 390, R10 ve yarım durum denetimi eklenmeden önce yazılmıştı. Diğer sınırlar allowlist'tedir.

## ARTEFAKT LISTESI
1. `scripts/ofis_guncelle.py`
2. `scripts/office_verifier_d259.ps1` (D-139 kopyası)
3. `superagent/03_briefs/D-259_BRIEF.md`
4. `superagent/03_briefs/D-259_allowlist.json`
5. `superagent/03_briefs/D-259_REPORT.md`
6. `superagent/03_briefs/D-259_INDEPENDENT_REVIEW.md`
7. `superagent/04_docs_memory_context/qa_reports/D-259.json`
8. `superagent/04_docs_memory_context/qa_reports/D-259-review.json`
9. `superagent/00_charter/DECISION_LOG.md` (yalnız sona satır)

## SELF-TEST LISTESI
Var olan `--self-test` içine eklenir; CI onu iki işletim sisteminde zaten koşuyor.
- R1: geri → HEAD eski SHA, `master` ref'i değişmez.
- R2: geri sonrası açılış güncellemesi yapılmaz.
- R3: güncele dön → başlangıç SHA'sı.
- R4: yerel değişmiş günlük iki yönde aynı SHA256.
- R5: başka izlenen dosya kirli → çıkış 1, HEAD aynı.
- R6: önceki ref yok ya da `master`'ın atası değil → çıkış 1.
- R7: izlenmeyen yerel dosya ezilecek → çıkış 1, dosya aynı.
- R8: portlardan biri açık → çıkış 1.
- R9: komut iki kez çalışır → ikinci kez değişiklik yok.
- R10: `HEAD.lock`, `master.lock` veya `index.lock` varken ya da index `HEAD`'den farklıyken iki komut da çıkış 1 verir; hiçbir şey değişmez, kilit durur.
- Var olan testler değişmeden geçer.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: eski_surum_gunluk_uyumu]` Eski kodun yeni günlüğü okuyabildiği bu komutla kanıtlanmaz.
- `[CAPABILITY_GAP: windows_canli]` Gerçek gidiş dönüş canlı denemede ölçülür.
- `[CAPABILITY_GAP: yarim_durum_onarimi]` Yarım durumu düzelten komut yok; bu karar yalnız durur ve söyler.
- `[CAPABILITY_GAP: tek_adim]` Yalnız bir önceki kayıtlı sürüme dönülür.

## REDDEDILENLER
`git reset --hard` (yasak), revert PR (yerel açılışı hemen kurtarmaz), otomatik geri dönüş (yanlış teşhiste sessiz sürüm değişimi).

## SIRA
D-253, D-254 ve D-255 ile ürün dosyası çakışması yok; ortak dosya yalnız `DECISION_LOG.md`. Merge sırası onlardan bağımsızdır.

## CIKTI
Yol, satır, SHA256, test sayısı, gap ve TRAP raporu. Merge, verify kaydı ve canlı deneme BUILDER'ın işi değildir.
