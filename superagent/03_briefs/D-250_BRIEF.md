# D-250 BRIEF — pilot okuma yolu Windows'ta zaman aşımında: toplu ACL doğrulama

## KARAR ID
D-250 · pilot makbuz doğrulaması Windows'ta her taramada dosya başına bir PowerShell süreci başlatıyor; tek taramada ~2,6 sn ölçüldü, konsolun 3,5 sn okuma zaman aşımını aşıyor ve operatör sonucu ekranda göremiyor.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: kullanıcı (merge ona ait).

## HEDEF
Windows'ta pilot kayıt okuma (lookup/scan) maliyetini, güvenlik değişmezini (her taramada ACL + içerik doğrulanır) koruyarak zaman aşımının güvenle altına indirmek ve konsolun okuma zaman aşımını ölçülen maliyete göre ayarlamak. Kanıt: Windows CI'da testler yeşil + kullanıcının makinesinde GEN-01 sonucu ekranda görünür (canlı kabul, ayrı ölçüm).

## KANIT (ölçüm — 2026-12-24, kullanıcı makinesi FINANSKODU, Windows 11, Python 3.11)
- `office_pilot.lookup("GEN-01")` (AGENT_OS_OFFICE_STREAM izole journal'a bağlı): 3 ölçüm, 2,60 / 2,71 / 2,71 sn.
- Parça ölçümü: `journal_id()` 0,002 sn · `lock_file` 0,000 sn · **`receipts(jid)` 2,56 sn** — maliyetin tamamı burada.
- Tek bir `_win_acl_verify` çağrısı (PowerShell süreci): 0,36–0,40 sn. Taramada doğrulanan dizin/dosya sayısı (~6+) ile çarpınca 2,5 sn'yi veriyor.
- `office3d/office3d_console.js` `refreshPilot` istemci zaman aşımı: 3500 ms (`AbortSignal.timeout(3500)`).
- Sonuç: servis yanıtı çoğu zaman sınırı aşıyor; operatörün ekranında "Güncel kayıt okunamadı". GEN-01 kartı ve özeti diskte sağlam (scan elle doğrulandı: WAITING_DECISION/operator_review, summary_sha256 yerinde) — veri kaybı yok, kusur okuma yolunda.
- Linux'ta `private_path` `os.chmod`/stat karşılaştırmasıdır (süreçsiz, mikrosaniye); bu yüzden D-249'un VM tarayıcı testleri ve bağımsız incelemesi bu kusuru yakalayamadı. Ders: Windows'a özgü süreç maliyeti Linux ölçümünde görünmez.

## TASARIM
1. **`tools/office_control.py` — `win_acl_verify_many(yollar, owner=False)`:** Tek PowerShell sürecinde birden çok yolun ACL doğrulaması. Kurallar `_win_acl_verify` ile aynı (korunan DACL, tek kural, sahip=mevcut kullanıcı SID, FullControl, Allow, devralınmamış; owner=True ise sahiplik sınaması). Yollar komut satırına/script'e gömülmez: JSON olarak stdin'den taşınır (ön inceleme O-3: ortam bloğu sınırı + miras sızıntısı yok). Boş liste süreç başlatmadan True döner. Süreç zaman aşımı/hata/parse edilemeyen çıktı → False (fail-closed). Tek yol için davranış `_win_acl_verify` ile eşdeğer olmalı.
2. **`tools/office_pilot.py` — `receipts()`:** Windows'ta doğrulanacak tüm dizin/dosya yolları tek seferde toplanıp `win_acl_verify_many` ile bir kez doğrulanır. Test seam'i için `os.name` okumaları `control._is_nt()`'e taşınır (davranış eşit; `os.name` patch'i pathlib'i kırdığı için seam zaten var). Yollar stdin JSON ile gider, ortam değişkeni YOK (ön inceleme O-3). İçerik doğrulaması (makbuz bayt karşılaştırması) ve `regular()` sınamaları her taramada değişmeden sürer. Linux dalı aynen kalır. Erken-dönüş (makbuz klasörü yok) davranışı korunur: o durumda yalnız root+parent doğrulanır, tek toplu çağrıyla.
3. **`office3d/office3d_console.js`:** `refreshPilot` zaman aşımı 3500→10000 ms. Gerekçe: toplu doğrulama sonrası beklenen maliyet ~0,5–0,7 sn, fakat toplayıcı yazarken kilit çakışması ve yük altındaki makine için pay. 10 sn üstü yanıt hâlâ hata sayılır.

Beklenen sonuç: scan başına PowerShell süreç sayısı N+2 → en çok 1. Windows'ta lookup ~2,6 sn → ~0,5 sn [ESTIMATED: doğrulama Windows CI ve kullanıcı makinesinde].

## ALTERNATIFLER + REDDEDILENLER
- **Yalnız zaman aşımını büyütmek:** REDDEDILDI — panel açıkken 5 sn'de bir 6+ PowerShell süreci doğar; operatör makinesini sürekli yorar, gecikme hissedilir kalır.
- **Süreç başına bir kez doğrulama (önbellek):** REDDEDILDI — taramada doğrulama değişmezini zayıflatır; ACL sonradan gevşetilirse servis fark etmez. Tasarım gereği bilinçli doğrulama, gerekçesiz kısılmaz.
- **ctypes ile Win32 API:** REDDEDILDI — stdlib ctypes ile ACL okuma yüzlerce satır, yeni hata yüzeyi; PowerShell zaten mevcut ve sınanmış.
- `private_path`'in token doğrulaması gibi diğer kullanımları: kapsam dışı — başlatma zamanı bir kez koşar, maliyet sorunu yok.

## DONDURULMUS
`unfrozen` dışındaki tüm yollar. Özellikle: `_win_acl_verify`/`_win_acl_write`/`protect_directory` gövdeleri değişmez (yeni işlev eklenir), D205 kapanış töreni, `validate_close`/`validate_review_close`, makbuz içerik şeması.

## TRAP LISTESI
T1..T16 geçerli. Özel: süreç sayısını testle sabitle; PowerShell script'inde yol enjeksiyonu olmamalı (yollar asla script metnine gömülmez); Linux davranışı bayt-bayt aynı kalmalı.

## LIMIT + HEDEF
- `tools/office_control.py`: limit <=760, hedef <=750 (şu an 716)
- `tools/office_pilot.py`: limit <=750, hedef <=745 (şu an 729)
- `office3d/office3d_console.js`: limit <=590, hedef <=585 (şu an 583)
- `tools/test_pilot_genel.py`: limit <=580, hedef <=575 (şu an 509; R11-R13 ekleriyle ~569 — ilk taslak 560 yetmedi, gerekçe raporda)
- `scripts/ci_regression.txt`: limit <=36, hedef <=35 (şu an 29; yalnız asgari sayı artar: test_pilot_genel 37→42)

## ARTEFAKT LISTESI
1. `tools/office_control.py` — kod + self-test.
2. `tools/office_pilot.py` — kod.
3. `office3d/office3d_console.js` — tek satır zaman aşımı.
4. `tools/test_pilot_genel.py` — R10..R12 testleri.
5. `scripts/office_verifier_d250.ps1` — D-249 kopyası, yalnız kimlik (bayt-eşitlik CI'da doğrulanır).
6. `scripts/ci_regression.txt` — asgari OK sayısı artar.
7. `superagent/03_briefs/D-250_BRIEF.md` — bu dosya.
8. `superagent/03_briefs/D-250_allowlist.json` — yazma kapsamı.
9. `superagent/03_briefs/D-250_PRE_REVIEW.md` — bağımsız ön inceleme.
10. `superagent/03_briefs/D-250_REPORT.md` — ölçüm raporu.
11. `superagent/03_briefs/D-250_INDEPENDENT_REVIEW.md` — final inceleme.
12. `superagent/04_docs_memory_context/qa_reports/D-250.json` — QA self-report.
13. `superagent/04_docs_memory_context/qa_reports/D-250-review.json` — review kaydı.
14. `superagent/00_charter/DECISION_LOG.md` — tek satır, sona.

## SELF-TEST LISTESI
- R10: Windows benzetimi olmadan, Linux'ta `receipts()` davranışı bayt-bayt aynı (mevcut R1-R9 + test_office_pilot gerilemesi 0).
- R11: `win_acl_verify_many` birim testi — koşturucu (runner) sahte: tek süreç çağrısı, boş liste süreçsiz True, hata/zaman aşımı/parse bozukluğu False; yolların script metnine gömülmediği doğrulanır.
- R12: `receipts()` Windows yolunda süreç sayısı — sahte `_is_nt`+sahte runner ile scan başına en çok 1 süreç; yanlış ACL sonucu scan'i fail-closed düşürür.
- R13 (manuel/CI windows): ci_verify.ps1 windows job'unda testler yeşil; zamanlama ölçümü rapora yazılır (sert eşik YOK — CI makinesi değişken, karar kullanıcı makinesindeki canlı ölçümle).

## CAPABILITY GAPS
- `[CAPABILITY_GAP: win_acl_olcum_ci]` — gerçek kullanıcı makinesi maliyeti CI'da birebir ölçülemez; canlı kabul kullanıcıda.

## CIKTI
Rapor: yollar + satir + SHA256, self-test sayımları, TRAP raporu, gap'ler. Commit/verify/denetim yapılmadı beyanı. Merge kullanıcınındır.
