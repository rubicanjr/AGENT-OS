# Gerçek Durum (kanıta bağlı) — D-208 bağımsız inceleme

- Depo ve PR: rubicanjr/AGENT-OS #61
- İncelenen SHA: c09550e0a95203ed27a91a9eb94cc42e4440b925
- Taban SHA: f52b435fa5ba2833ede80a464896925cbf0abb79
- Operatör / reviewer: rubicanjr (human)
- reviewer_model: human
- Builder: devin
- builder_model: UNVERIFIED (kesin model sürümü doğrulanamadı)
- Operatör kararı, 15 Aralık 2026: “D-208 `c09550e0` adayının inceleme sonucunu kabul ediyorum.”

Operatör GitHub'daki aday kodunu ve gerçek Windows kısayol kabul kaydını inceledi. Codex teknik doğrulama ve bu belgenin hazırlanmasına destek verdi. Builder'ın ölçümleri ile Codex'in yerel test sonuçları aşağıda kendi kaynaklarıyla belirtilmiştir.

## Kanıt ve bulgular

- GitHub karşılaştırması, tabanın adayın atası olduğunu ve adayın 16 dosya değiştirdiğini gösterdi. [Aday farkı](https://github.com/rubicanjr/AGENT-OS/compare/f52b435fa5ba2833ede80a464896925cbf0abb79...c09550e0a95203ed27a91a9eb94cc42e4440b925)
- `tools/office_pairing.py`, tek kullanımlık bileti 30 saniye ile sınırlar. Bellek oturumu 30 dakika, işlem onayı 60 saniye sürer. Onay özeti `approval` ve `confirm` ayrıldıktan sonra kalan gövdeyi kapsar. Sohbetin `text` alanı `run_intent()` tarafından bu gövdeyle iletilir. Dolayısıyla metnin sunucu özetinin dışında kaldığı iddiası aday koduyla uyuşmuyor. [Eşleştirme ve onay](https://github.com/rubicanjr/AGENT-OS/blob/c09550e0a95203ed27a91a9eb94cc42e4440b925/tools/office_pairing.py#L11-L84) · [Control akışı](https://github.com/rubicanjr/AGENT-OS/blob/c09550e0a95203ed27a91a9eb94cc42e4440b925/tools/office_control.py#L164-L202)
- Karar kimliği boşken `health` ve `status` çalışabilir. `POST /intent` isteğindeki oturum veya token doğrulaması devam eder. Boş karar kimliğiyle karar günlüğü kaydı oluşturulmaz. [Control kimlik doğrulaması](https://github.com/rubicanjr/AGENT-OS/blob/c09550e0a95203ed27a91a9eb94cc42e4440b925/tools/office_control.py#L235-L281)
- Devin'in izole Windows kısayolu iki açılışta 15/15 geçti. Ayrı olarak gerçek `OFIS_AC` soğuk açılışında B görevi ve karar kimliği 201 ms'de doğrulandı, eski onay kartı 213 ms'de kalktı, `commit` kilidi 222 ms'de doğrulandı. Karar ve işlem değişimlerinde kart kalktı ve kilit korundu. Ayrı test günlüğündeki üçüncü satır, karar kimliği doluyken yapılan `health` işleminin denetim kaydıydı. Devin geri dönüşte ana günlük SHA-256 eşleşmesini ve üç servisin HTTP 200 verdiğini raporladı. [Windows kanıtı](https://github.com/rubicanjr/AGENT-OS/pull/61)
- GitHub Actions koşusunda adayın Ubuntu ve Windows işleri başarılıydı. Gate'te D-208 karar satırı ile bağımsız inceleme kaydı eksikti. Yeni kapanış commit'inin CI sonucu bu belge düzenlenirken mevcut değildi. [GitHub Actions](https://github.com/rubicanjr/AGENT-OS/actions/runs/49288728974)

## Codex tarafından çalıştırılan kontroller

| Komut | Çıkış | Sonuç |
| --- | --- | --- |
| `python3 -B tools/office_pairing.py --self-test` | 0 | Aday dosyasından 24/24 geçti. |
| `python3 -B scripts/ci_gate.py --self-test` | 0 | Tabanın gate kodu ve korunan yol listesiyle 88/88 geçti. Bu kontrol PR gate koşusundan ayrıdır. |
| `python3 -m json.tool superagent/03_briefs/D-208_allowlist.json` | 0 | Aday izin listesi geçerli JSON. Üç kapanış yolu listede. |

## Operatör sonucu

Bu incelemede değerlendirilen kanıtlar üzerinden doğrulanmış ürün bulgusu kaydedilmedi. Yüksek 0, orta 0, düşük 0. Karar kaydı ve bağımsız inceleme belgelerinin eksikliği, adayın CI koşusundaki kapanış engeliydi.

D-208 CLOSED_WITH_GAPS. Gerçek Windows açılışı ve yerel günlük geri dönüşü Devin'in ölçümüyle belgelenmiştir. Codex canlı Windows testini tekrar çalıştırmadı. Operatör yukarıdaki kanıtları değerlendirerek adayı kabul etti. Merge için kapanış commit'inde gate, ubuntu ve windows kontrolleri başarılı olmalı.
