# D-217 · Yapılandırılmış çıktı doğrulama ve onarım katmanı

## KARAR ID
D-217 · FULL_SECURE · d-217-structured-output · master 7be5c7997937bdf0a951de165100ff7200484a91

## ROL
Devin ARCHITECT ve BUILDER. GitHub Actions VERIFIER. Bağımsız inceleme ve Rubi'nin birleştirme kararı gerekir.

## HEDEF
Model yanıtını güvenilir kayda çevirmeden önce katman katman denetleyen stdlib bileşeni üret.
finish_reason, boş içerik, JSON sözdizimi, şema ve iş kuralı hatalarını ayrıştır.
Hata ayrıntısını onarım çağrısında kullanılabilen kısa ve makine okunur biçimde ver.
Agent runner yalnız açık output_contract varken tek onarım denemesi ve deterministik fallback uygular.

## KANIT
Bootcamp M2/M3 kaynakları: finish_reason ayrı denetlenir; prompt-only JSON yeterli değildir.
Uygulama tarafı validation, constrained decodingden bağımsız zorunludur.
M3 akışı: kontrol, doğrulama, onarım, fallback. Hata mesajında alan konumu ve iki karşılaştırılan değer bulunur.
Mevcut tools/verification.py yalnız tamamlanma sözleşmesi ölçer; finish_reason ve JSON Schema katmanı yoktur.
tools/agent_runner.py canlı yanıtta yalnız message.content okur; finish_reason görünmez.
tools/office_pilot.py alan doğrulamasını göreve özel yapar; genel kullanılabilir katman yoktur.
Scope Ladder 3: stdlib json ve mevcut runner yeterli. Canlı sağlayıcı veya yeni paket gerekmez.

## DONDURULMUS
İzin listesi dışındaki bütün yollar. Control, Bridge, journal, ofis UI, skill kaynakları ve kimlik bilgileri salt okunur.

## TRAP LISTESI
T1–T6 kapsam, QA 5/3/0, mutlak yollar, ölçüm, limit payı ve CI rol ayrımı.
T7–T10 journal yazımı yok, UI yok, mevcut testler korunur, kanıt repo içinden.
T11–T16 Python dosyaya yazılır, yeni paket/CDN/localStorage/exec/token çıktısı yok.

## LIMIT + HEDEF
Allowlist limits üst sınırdır. Teslimde her dosya ölçülür ve pay bırakılır.

## ARTEFAKT LISTESI
- superagent/03_briefs/D-217_BRIEF.md · karar ve kabul ölçütleri · 120 / 100
- superagent/03_briefs/D-217_allowlist.json · yol, limit ve test tanımı · 90 / 75
- scripts/office_verifier_d217.ps1 · D-139 şablonunun yalnız kimlik değişmiş kopyası · 125 / 115
- tools/structured_output.py · yanıt zarfı, JSON ve şema/iş kuralı doğrulayıcı · 230 / 205
- tools/agent_runner.py · finish_reason taşıma ve output_contract onarım/fallback · 285 / 260
- tools/test_agent_runner.py · runner sözleşme testleri · 165 / 145
- scripts/ci_regression.txt · structured_output regresyon tabanı · 30 / 24
- superagent/03_briefs/D-217_REPORT.md · ölçümler ve açık kabul adımları · 100 / 85
- superagent/04_docs_memory_context/qa_reports/D-217.json · BUILDER öz değerlendirmesi · 30 / 20
- superagent/00_charter/DECISION_LOG.md · yalnız operatör karar satırı
- superagent/03_briefs/D-217_INDEPENDENT_REVIEW.md · yalnız bağımsız inceleyici raporu
- superagent/04_docs_memory_context/qa_reports/D-217-review.json · yalnız bağımsız inceleme kaydı

## SELF-TEST LISTESI
R1 · finish_reason length/refusal ve boş içerik layer0 olarak reddedilir; ham çıktı rapora girmez.
R2 · Bozuk JSON layer1, eksik/yanlış tip/fazla alan/enum layer2 üretir.
R3 · İş kuralı ve isteğe özgü doğrulayıcı layer3/4 ayrılır; hata metni loc/type/msg içerir.
R4 · repair_decision deneme hakkı varken repair, dolunca fallback, rette reject üretir.
R5 · Runner output_contract olmadan eski davranışı korur; geçerli JSON güvenilir kabul edilir.
R6 · Runner ilk geçersiz yanıtı kısa hata ile bir kez onarır; ikinci başarısızlıkta fallback döner.
R7 · Mevcut 13 runner testi ve structured_output self-test çıkış 0; journal SHA değişmez.

## CAPABILITY GAPS
[CAPABILITY_GAP: constrained_decoding] Sunucu tarafı grammar/token masking bu kararda yok.
[CAPABILITY_GAP: live_provider_validation] Gerçek sağlayıcı çağrısı yapılmaz; transport taklit edilir.
[CAPABILITY_GAP: independent_review] Bağımsız ön inceleme yapılmadı.

## REDDEDILENLER
Canlı model çağrısı, Pydantic bağımlılığı, ofis pilotuna yeniden bağlantı, UI ve genel JSON Schema desteği.

## CIKTI
BUILDER dalda commit ve PR açar. Rapor ölçümleri, hashleri, test sayımlarını ve boşlukları içerir.
