# D-216 · Güncel beceriden ajan paketi üretimi

## KARAR ID
D-216 · FULL_SECURE · d-216-agent-package · master 1f818426c0e1907c988c8595229ada0d32ea8f77
Faz A tabanı · git fetch origin master, git pull --ff-only origin master,
git merge-base --is-ancestor origin/master HEAD.

## ROL
Devin ARCHITECT ve BUILDER. CI doğrular. Bağımsız inceleme ve Rubi'nin birleştirme kararı gerekir.

## HEDEF
Güncel beceriyi doğrula, eski biçimle uyumu koru, araç iznini yalnız açık bildirimden al.
Dağıtılan paket güncel kaynakla uyuşmadığında CI durmalı.

## KANIT
İki temiz Ubuntu klonunda paketleyici çıkış 1. tools/agent_packager.py:46 eski alanları arıyor.
Kaynak lint kontrolünü geçiyor. Aynı araçta satır 129 üretilmemiş dosyayı okuyor.
Taban satırları paketleyici 156, kayıtlı paket 38, regresyon listesi 21. Runner 13 kontrol.
Scope Ladder 3 · mevcut lint tek başına paket üretemiyor. Python standart kütüphanesi yeterli.
Tehditler · eski çıktının başarı sayılması, hatalı araç izni, kayıp kısıtlar ve eşzamanlı test çakışması.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. Kaynak beceri, model seçimi, ofis ve günlük salt okunur.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, ölçüm, limit payı, bağımsız CI.
T7–T10 günlük ve UI yazımı yok, testler korunur, kanıt repodan.
T11–T16 PowerShell ayrımı, lisans, stdlib, kalıcı tarayıcı verisi yok, sabit testler ve sır koruması.

## LIMIT + HEDEF
İlk sekiz satırdaki sınır ve hedefler izin dosyasına bağlıdır. Son üç kayıt bağımsız kapanış içindir.

## ARTEFAKT LISTESI (tek tek sayili)
- superagent/03_briefs/D-216_BRIEF.md · D-216 kapsamı ve kabul ölçütleri · 80 / 65
- superagent/03_briefs/D-216_allowlist.json · Yol, limit ve test tanımı · 75 / 60
- scripts/office_verifier_d216.ps1 · D-139 şablonunda yalnız karar numarası · 125 / 115
- tools/agent_packager.py · Güncel ve eski biçim, kaynak eşliği, araç listesi ve paket testleri · 285 / 260
- superagent/05_skills/agent_packages/skill_premium_elevation.agent_package.json · Yalnız güncel kaynaktan üretilen paket · 55 / 48
- scripts/ci_regression.txt · Paketleyici test tabanını ekle · 26 / 22
- superagent/03_briefs/D-216_REPORT.md · Ölçümler ve açık kabul adımları · 70 / 58
- superagent/04_docs_memory_context/qa_reports/D-216.json · BUILDER öz değerlendirmesi · 28 / 20
- superagent/00_charter/DECISION_LOG.md · Yalnız operatör karar satırı
- superagent/03_briefs/D-216_INDEPENDENT_REVIEW.md · Yalnız bağımsız inceleyici raporu
- superagent/04_docs_memory_context/qa_reports/D-216-review.json · Yalnız bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 · agent_packager güncel kaynağı ve eski v1 kısıtlarını korur. Geçersiz girdi reddedilir.
R2 · Kayıtlı paket, üretim zamanı dışında yeni paketle eşleşir. Değiştirilen paket testte reddedilir.
R3 · Eksik veya boş izin sıfır araç verir. Geçersiz şema eski çıktıyla başarı üretemez.
R4 · test_agent_runner ve skill_lint çıkış 0. CI regresyon tabanı artar.
R5 · İki bağımsız geçici dizinde eşzamanlı paket testi çıkış 0 döndürür.

## CAPABILITY GAPS
[CAPABILITY_GAP: independent_review] Bağımsız ön inceleme yapılmadı.
[CAPABILITY_GAP: live_handoff] Gerçek model devri ayrı çalışma.

## REDDEDILENLER
Canlı sağlayıcı, araç çalıştırma ve yeni yetkiler bu düzeltmenin dışında.

## CIKTI
BUILDER dalda commit ve PR açar. Rapor ölçümleri, açık riskleri ve dosya özetlerini içerir.
