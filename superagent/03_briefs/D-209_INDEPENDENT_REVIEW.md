# Bağımsız İnceleme — D-209 · İzole ofis pilotu ve D-205 kaynak doğrulaması (PR #62)

- İncelenen SHA: 6364087b0b00f5efc3608e6198cda4ce66769b06
- Taban SHA: 2389c5840c2686fba73a8804af489a67bc722ebb
- PR: https://github.com/rubicanjr/AGENT-OS/pull/62
- Reviewer: claude (kritik=true, REVIEWER_REGISTRY)
- reviewer_model: claude-opus-5
- Builder: devin
- builder_model: UNVERIFIED
- İnceleme türü: salt-okunur, bağımsız kod incelemesi; kod değiştirilmedi, commit/push/merge yapılmadı, gerçek Devin API çağrısı başlatılmadı.

## Kapsam beyanı — yalnız varsayılan kapalı hazırlık kodu

Bu rapor yalnız **varsayılan kapalı hazırlık kodunu** değerlendirir: 11 dosyalık fark (`tools/office_pilot.py`, `tools/d205_evidence.py`, `tools/office_control.py` pilot yolu, `office3d/office3d_console.js` kartı, `scripts/office3d_harness.mjs` kontrolleri, `scripts/office_verifier_d209.ps1`, brief/allowlist/rapor/QA). Pilot izole journal yokken sunulmaz; bu PR canlı ofise, ana günlüğe, dispatcher'a veya Bridge'e dokunmaz. Rapor, gerçek Builder pilotunu **kapatmaz**.

## Açık kalanlar (kapanış bu engelleri kaldırmaz)

- **Gerçek Builder ON_HOLD:** [CAPABILITY_GAP: office_session_api] sürüyor. Ofis sunucusunda `UseDevinSessions` yetkili Devin v3 erişimi ve sağlayıcıda ek harcamayı engelleyen kota ayarı doğrulanamadı. Gerçek Devin API çağrısı ve Builder oturumu sayısı 0.
- **Erişim ve kota engeli:** `DEVIN_API_KEY` / `DEVIN_ORG_ID` doğrulanmadan ve `AGENT_OS_PILOT_QUOTA_ONLY=confirmed` beyanının arkasındaki olgusal kota doğrulaması yapılmadan pilot etkinleştirilmemelidir (`tools/office_pilot.py:65-72`). Bu beyan tek başına teknik kanıt değildir.
- **Control yeniden başlatma bulgusu (ORTA-1, aşağıda):** devam eden oturumun sonuç sorgusu otomatik sürmez; görev aynı task ve başka pilot işi için kilitlenebilir. Pilot öncesi operatör kurtarma runbook'u şarttır.
- **Gerçek sözleşme ölçülmedi:** Devin v3 POST/GET şekli, durum değerleri, işçinin ayrı worktree davranışı ve test edilmemiş dallar gerçek çağrıyla ölçülmedi (aşağıda DÜŞÜK-1).

## Kanıt ayrımı

### Bu aday commit üzerinde CI ile doğrulananlar — koşu 49477609828

Koşu: https://github.com/rubicanjr/AGENT-OS/actions/runs/49477609828 (`CI_HEAD_SHA=6364087b0b00f5efc3608e6198cda4ce66769b06`)

- `windows` job başarılı: karar verifier `-DryRun` verdict=PASS, checks=20; allowlist testlerinden `test_office_pilot` 11/11 geçti (geçerli teslim, bozuk belge satırı, bozuk blob, yanlış oturum, yinelenen/zaman-aşımı, onay bağlaması, ana-günlük koruması, yerel HTTP kartı). `office_control` self-test 52 OK (iki platformda), CORS geçti, `journal_sha_unchanged` geçti.
- `ubuntu` job başarılı: genel self-testler ve `node --check office3d/office3d_console.js` sözdizimi geçti.
- `gate` job başarısız: yalnız iki kapanış eksikliği — head `DECISION_LOG`'da D-209 satırı yok (`scripts/ci_gate.py:425-426`) ve bağımsız review kaydı yok (`scripts/ci_gate.py:338`). Bu koşunun `gate` job'ı başarısız olduğu için bu koşudan PASS verify kaydı **üretilmez ve kullanılmaz** (`scripts/ci_gate.py:331-332`).

### Builder yerel ölçümü (CI kanıtı değil)

- Konsol harness 48/48 yerel sonucu Builder'ın VM ölçümüdür; bu koşudaki CI `scripts/office3d_harness.mjs` dosyasını koşmaz (yalnız `node --check`). Ayrı gösterilir; CI sonucu gibi sunulmaz.
- `D-209_REPORT.md` ölçümleri yama öncesi taslağa aittir ve raporda açıkça öyle beyan edilmiştir.

### Gerçek Builder'da henüz ölçülmeyenler

- Devin v3 API sözleşmesinin tamamı; işçinin kaydedilen SHA ile detached worktree açması; gerçek oturum teslimi; kota/erişim; çok-süreç claim yarışı; `builder_stopped`, `missing_session`, HTTP hata dalları.

## Tehdit değerlendirmesi

| Tehdit | Yüzey (dosya:satır) | Önlem | Kalan risk |
|---|---|---|---|
| Yinelenen/eşzamanlı gönderim ikinci oturum açar | `tools/office_pilot.py:157-174,177` | Aynı süreçte `LOCK`; claim (`open("x")` :170) + `SCHEDULED` kartı (:174) POST'tan önce kalıcı; aynı task tekrarı kart döner (:158-160); farklı aktif task `pilot_busy` (:161-164) | Çok-süreç yarışı kodda `O_EXCL` ile doğru, test tek süreçte thread'lerle sınırlı |
| Belirsiz HTTP yanıtında ikinci POST | `tools/office_pilot.py:188-190` | `submission_uncertain`; claim ve kart kalıcı; journal silinse bile claim ikinci POST'u engeller (test `tools/test_office_pilot.py:156-159`) | Yok (fail-closed) |
| Yanlış oturum/SHA/görev kabulü | `tools/office_pilot.py:130-140`, `tools/d205_evidence.py:27-31,78-99` | Oturum kimliği sağlayıcıdan; GET `session_id` eşleşmezse `session_mismatch`; blob kimlikleri, `task_id`+`source_sha` ve 14 dosya satırları katı karşılaştırılır; beklenen küme işçiden bağımsız türetilir (evidence:40-72), test regex ile çapraz doğrular (test:22-37) | Gerçek API şekli ölçülmedi |
| Zaman aşımı veya kesintide DONE | `tools/office_pilot.py:126-151`, `tools/office_control.py:98-99` | Pilot görevi genel `emit` ile yazılamaz; timeout `result_timeout`, GET hatası `result_unavailable`; pilot yalnız SCHEDULED/IN_PROGRESS/WAITING_DECISION/ON_HOLD üretir | DÜŞÜK-3: geçici GET hatası görevi yakar |
| Control yeniden başlarsa görev kilitlenir | `tools/office_pilot.py:183-184` | Çift oturum yok (claim+kart kalıcı); journal okunabilirse kart korunur | ORTA-1: otomatik devam yok, kurtarma runbook'u gerekir |
| Onay tekrarı / yanlış gövde | `tools/office_control.py:181-187`, `tools/office_pilot.py:155` | Pairing tek-kullanımlık digest bağlaması (`tools/office_pairing.py:74-81`); pilot gövdesi alan kümesi sabit; görev biçimi sunucuda doğrulanır | Yok |
| Ana günlük / canlı ofis kirlenmesi | `tools/office_pilot.py:21-29`, `tools/office_control.py:178-179` | İzole journal şartı (repo altında `.d209-*` klasöründe `pilot.jsonl`, symlink/hardlink reddi); yoksa pilot 403 | Yok; CI `journal_sha_unchanged` doğruladı |
| Konsolda stale kart gösterimi | `office3d/office3d_console.js:139-177,195-199` | `readVersion` koruması; yalnız seçili task kartı `textContent` ile gösterilir; görev değişiminde temizlenir | Yok |

## Bulgular

### YÜKSEK — yok

Merge-blocker YÜKSEK bulgu yok.

### ORTA-1 · Control yeniden başlarsa görev süresiz kilitlenir; kurtarma yolu belgelenmemiştir

- **Yer:** `tools/office_pilot.py:183-184` (daemon thread), `tools/office_pilot.py:158-164` (tekrar/pilot_busy mantığı), `tools/office_control.py:98-99` (genel emit yasağı).
- **Senaryo:** Oturum açıldıktan ve `IN_PROGRESS` yazıldıktan sonra Control süreci kapanırsa sonuç sorgusu (`collect`) ölür ve bir daha başlamaz. Aynı task kartı döndürür (yeni POST yok), ama farklı bir pilot task'ı da `pilot_busy` ile süresiz bloklanır. Genel `emit` intent'i bu task'ları yazamadığından operatörün elinde belgelenmiş kurtarma yoktur. Ayrıca crash, POST başarısı ile `IN_PROGRESS` kaydı arasına denk gelirse sağlayıcıda yetim oturum kalabilir.
- **Öneri (pilot öncesi, bu PR'ın kapanışını bloklamaz):** operatör kurtarma runbook'u yazılmalı — izole journal'a tutarlı kart JSON'lu `TRANSITION:ON_HOLD` kaydının nasıl append edileceği ve `card_conflict` (`tools/office_pilot.py:111-112`) durumunda izlenecek yol belgelenmeli; pilot etkinleştirilmeden önce bu prosedür prova edilmelidir.

### DÜŞÜK-1 · Bazı güvenli dallar test edilmemiştir

- **Yer:** `tools/office_pilot.py:144-146` (`builder_stopped`), `:179-180` (`missing_session`), `:83-87` (HTTP durum/org).
- **Senaryo:** Test sağlayıcısı yalnız `running/finished` anlık yanıtını veriyor (`tools/test_office_pilot.py:72-75`). Bu dallar fail-closed yönde (`ON_HOLD`) olduğundan yanlış kabul üretmezler; ancak gerçek API sözleşmesi ilk gerçek denemede ölçülecektir.
- **Öneri:** Pilot ölçümünde bu dallara ait senaryolar ayrıca kaydedilmelidir.

### DÜŞÜK-2 · Konsol harness kanıtı CI'da değildir

- **Yer:** allowlist `tests` listesinde harness yok; `scripts/ci_verify.sh` ve `scripts/ci_verify.ps1` harness'ı koşmaz.
- **Senaryo:** 48/48 Builder yerel ölçümüdür. Konsol mantığı kod incelemesinde doğru bulundu (`office3d/office3d_console.js:145-177,233-247` harness kontrolleri: onay şekli, eksik oturum görünürlüğü, stale yanıt reddi).
- **Öneri:** Harness ileride CI'a bağlanırsa kanıt sınıfı değişmelidir.

### DÜŞÜK-3 · Geçici GET hatası görevi yakar

- **Yer:** `tools/office_pilot.py:149-151`.
- **Senaryo:** Tek bir geçici ağ hatası sorguyu yeniden denemeden `result_unavailable` yazar. Fail-closed; kullanılabilirlik ödünleşimi.

### DÜŞÜK-4 · Claim dayanıklılığı

- **Yer:** `tools/office_pilot.py:170-173`.
- **Senaryo:** Rezervasyon dosyası fsync'lenir; üst dizin girdisi fsync'lenmez. Mevcut journal append'inin de fsync'i yoktur (`tools/office_stream.py:62-63`); pratik risk düşüktür.

## Bu oturumda koşulan kanıt komutları

Aşağıdaki komutlar bu bağımsız inceleme oturumunda izole çalışma alanında gerçekten koşulmuştur; çıkış kodları kayıttaki `exit` değerleriyle aynıdır. Komut metinleri raporda aynen geçmektedir.

| Komut | Çıkış | Sonuç |
|---|---|---|
| git rev-parse --verify 6364087b0b00f5efc3608e6198cda4ce66769b06^{commit} | 0 | Aday commit repoda çözülür. |
| git diff --name-only 2389c5840c2686fba73a8804af489a67bc722ebb...6364087b0b00f5efc3608e6198cda4ce66769b06 | 0 | 11 dosya; allowlist ile uyumlu. |
| git merge-base --is-ancestor 2389c5840c2686fba73a8804af489a67bc722ebb 6364087b0b00f5efc3608e6198cda4ce66769b06 | 0 | Taban, adayın atasıdır. |
| python -B scripts/ci_gate.py --self-test | 0 | SELFTEST PASS (88/88). Gate kodu bu koşudan ayrıdır. |
| python -m json.tool superagent/03_briefs/D-209_allowlist.json | 0 | Allowlist geçerli JSON. |

Not: Bu komutlar kısa sözleşme kontrolleridir. Pilot testlerinin 11/11 kanıtı aday commit'te koşu 49477609828 `windows` job'unun D-209 `-DryRun` sonucundan gelir; bu oturumda yeniden koşulmamıştır.

## Sonuç

- YUKSEK: 0, ORTA: 1, DUSUK: 4.
- İncelenen tam SHA: 6364087b0b00f5efc3608e6198cda4ce66769b06
- Merge tavsiyesi: YÜKSEK bulgu olmadığından, gate'in gereken iki kapanış kaydı (bu rapor + review kaydı, DECISION_LOG satırı) tamamlandığında ve kapanış commit'inde `gate`, `ubuntu`, `windows` yeşil olduğunda hazırlık değişikliği olarak birleştirilebilir. Bu, gerçek pilot için GO değildir; gerçek Builder ON_HOLD kalır ve yukarıdaki erişim/kota engeli ile ORTA-1 runbook'u pilot öncesi ayrıca kapatılmalıdır.
- D-209-verify.jsonl aşaması: PASS verify kaydı yalnız `gate` job'unun başarılı olduğu bir CI koşusundan üretilir (`scripts/ci_gate.py:301-332,472-493`). Bu nedenle kayıt, kapanış dosyaları (rapor, review kaydı, DECISION_LOG satırı) push edildikten sonra yeşil koşuda üretilir ve sonraki kapanış-only commit ile eklenir; kırmızı koşu 49477609828'den kayıt alınmaz.


## PR #62 · Delta inceleme kapsamı

Başlangıç e0a7b6b94386e2c2c6de1005c7938ce3e1900542. Pilot ON_HOLD. Scope Ladder 3.

- R8. Bridge olay ve snapshot yanıtlarında D-209 kartının özel alanları görünmez.
  Eşleştirilmiş Control tam kartı döndürür. Normal olaylar ve durum satırları korunur.
- R9. Yerel kapsam denetiminde pilot günlük ve rezervasyonları ihlal üretmez.
  Aynı dizinde other.py, other.claim, hatalı adlar, alt dizindeki günlük ve kaynak değişiklikleri görüldü.
- Geçersiz klasör adı iki Git harf ayarında da görünür. core.ignorecase=true altında yalnız
  harf büyüklüğünde ayrışan dosya adları aynı kurala uyar. Kapsam denetimi bu Git ayarını kullanır.
- R10. Otomatik kimlik, devam eden veya sonucu belirsiz isteğin tekrarında korunur. Kesin sonuçta yeni
  görev yeni kimlik alır. Seçili veya elle girilmiş görev tekrarı aynı kimliği kullanır.

## Bu oturumda koşulan kanıt komutları

Aşağıdaki komutlar bu bağımsız inceleme oturumunda izole çalışma alanında gerçekten koşulmuştur; çıkış kodları kayıttaki `exit` değerleriyle aynıdır. Komut metinleri raporda aynen geçmektedir.

| Komut | Çıkış | Sonuç |
|---|---|---|
| git rev-parse --verify b327efde902c5394aff22830fcd4ab2c78b0dde4^{commit} | 0 | Aday commit repoda çözülür. |
| git diff --name-only 2389c5840c2686fba73a8804af489a67bc722ebb...b327efde902c5394aff22830fcd4ab2c78b0dde4 | 0 | 11 dosya; allowlist ile uyumlu. |
| git merge-base --is-ancestor 2389c5840c2686fba73a8804af489a67bc722ebb b327efde902c5394aff22830fcd4ab2c78b0dde4 | 0 | Taban, adayın atasıdır. |
| python -B scripts/ci_gate.py --self-test | 0 | SELFTEST PASS (88/88). Gate kodu bu koşudan ayrıdır. |
| python -m json.tool superagent/03_briefs/D-209_allowlist.json | 0 | Allowlist geçerli JSON. |

Not: Bu komutlar kısa sözleşme kontrolleridir. Pilot testlerinin 11/11 kanıtı aday commit'te koşu 49477609828 `windows` job'unun D-209 `-DryRun` sonucundan gelir; bu oturumda yeniden koşulmamıştır.

## Sonuç

- YUKSEK: 0, ORTA: 1, DUSUK: 4.
- İncelenen tam SHA: b327efde902c5394aff22830fcd4ab2c78b0dde4
- Merge tavsiyesi: YÜKSEK bulgu olmadığından, gate'in gereken iki kapanış kaydı (bu rapor + review kaydı, DECISION_LOG satırı) tamamlandığında ve kapanış commit'inde `gate`, `ubuntu`, `windows` yeşil olduğunda hazırlık değişikliği olarak birleştirilebilir. Bu, gerçek pilot için GO değildir; gerçek Builder ON_HOLD kalır ve yukarıdaki erişim/kota engeli ile ORTA-1 runbook'u pilot öncesi ayrıca kapatılmalıdır.
- D-209-verify.jsonl aşaması: PASS verify kaydı yalnız `gate` job'unun başarılı olduğu bir CI koşusundan üretilir (`scripts/ci_gate.py:301-332,472-493`). Bu nedenle kayıt, kapanış dosyaları (rapor, review kaydı, DECISION_LOG satırı) push edildikten sonra yeşil koşuda üretilir ve sonraki kapanış-only commit ile eklenir; kırmızı koşu 49477609828'den kayıt alınmaz.
