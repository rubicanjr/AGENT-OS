# Claude Academy uygulama rehberi

Bu rehber, [Claude Code in action](https://academy.claude.com/courses/claude-code-in-action) derslerini AGENT OS'un gerçek görev pilotuna uyarlar. Çalışma sözleşmesi ve sürüm koşulları için [AGENTS.md](../../AGENTS.md), [bağımsız inceleme şablonu](../00_charter/REVIEW_BRIEF_TEMPLATE.md) ve [yol haritası](../ROADMAP_EXECUTION_PLAN.md) esas alınır.

## Bir görevi başlat ve yönlendir

1. Brief'e görev kimliğini, tabanı, izinli yolları, beklenen değişikliği, testleri ve durma koşulunu yaz. Uzun işte planı düzenleme başlamadan gözden geçir.
2. Adaya ayrı bir çalışma alanı ver. İnceleme için incelenecek tam SHA'yı aç. Canlı ofiste kullanılan checkout'u inceleme alanı olarak kullanma.
3. Oturum uzarsa özetin görev kimliğini, taban ve aday SHA'larını, değişen yolları, önceki test sonuçlarını ve sonraki adımı korumasını iste. Yerel geri alma yaptıysan diff'i tekrar kontrol et.

## Aynı aday için teslim kanıtı

Bu tablo görev kartında veya mevcut brief raporunda kullanılabilir.

| Kanıt | Rapora yazılacak veri |
| --- | --- |
| Aday ve taban | PR veya görev kimliği, 40 haneli aday SHA, ortak ata veya kullanılan taban |
| Değişiklik kapsamı | Taban ve aday arasındaki dosya farkı, izin listesine göre beklenmeyen yollar |
| Yerel ölçüm | Çalıştırılan komut, çıkış kodu ve ilgili çıktı. Ölçülmediyse nedeni |
| GitHub CI | Aynı adayın run bağlantısı ve `ubuntu`, `windows`, `gate` durumları |
| Bağımsız inceleme | İncelenen SHA, bağımsız reviewer kaydı gerekip gerekmediği, bulgular ve açık koşul |
| Operatör kararı | Bekliyor, düzeltme gerekli veya operatörce kabul edildi |

D-206 örneğinde taban belirtilmeden çalıştırılan `--frozen-only` yalnız çalışma ağacını ölçer. PR farkı için tabanı ver ve komutun çıkış kodunun yanında `FROZEN_VIOLATIONS=0` çıktısını kontrol et. Bunu yerel kapsam kanıtı olarak kaydet. GitHub `gate` sonucu için ilgili adayın CI koşusuna bak. Builder öz değerlendirmesini ve otomatik inceleme yorumunu bağımsız reviewer kaydı yerine kullanma. Merge operatörün kararıdır.

### İlk pilot ve kabul vakaları

Sonraki uygun işte, örneğin [yol haritasındaki gerçek görev pilotunda](../ROADMAP_EXECUTION_PLAN.md), mevcut brief ve rapor içinde tabloyu doldur. Örnek ilk görev, D-205'in temiz Windows kurulumu için gerekli dosyaları repo belgelerinden kaynak satırlarıyla çıkarmaktır. İkinci göz, aynı aday ve kanıt üzerinden sonucu denetler.

| Vaka | Beklenen durum |
| --- | --- |
| Son adayın üç CI sonucu başarılı, gereken inceleme kaydı mevcut | Operatör kararına hazır |
| Yerel test ve kapsam kontrolü başarılı, GitHub gate bekliyor veya başarısız | Bekliyor veya düzeltme gerekli |
| CI veya inceleme başka bir SHA'ya ait | Son aday için kanıt yeniden doğrulanır |
| Değişen yol izin listesi dışında | İş durur, kapsam ihtiyacı operatöre bildirilir |

## Dokuz dersten alınacak uygulamalar

| Ders | Uygulama |
| --- | --- |
| 01 · Uzun oturumlar | Brief, ölçülebilir bitiş koşulu, kontrollü özet ve görev başına ayrı çalışma alanı |
| 02 · CLAUDE.md | Kısa Claude başlangıç talimatı ve yürürlükteki repo kurallarına bağlantı. Teknik yaptırım için mevcut GitHub ve CI koşulları |
| 03 · Doğrulama skill'leri | Tekrarlanan kanıt toplama prosedürünü mevcut doğrulayıcılarla çalışacak şekilde tasarla. Şablonu kısa, örnekleri ayrı tut |
| 04 · İzin modları | İncelemeye salt okunur yetki ver. Gözetimsiz yazma gerekirse yalnız onaylı çalışma alanı ve araç kapsamını kullan |
| 05 · Hook'lar | Bir sonraki uygulama pilotunda kanıt eksikliği için Stop davranışını sınayabilirsin. PR kabulü mevcut CI ile ölçülür |
| 06 · Zamanlanmış işler ve headless | İlk otomasyon adayı salt okunur PR durum özeti. Başarılı, bekleyen ve başarısız kontrolleri son SHA'ya bağla |
| 07 · GitHub ve inceleme | Yönetilen inceleme bulguları yardımcı kanıttır. Bağımsız reviewer ve kapanış koşulları repo sözleşmesinden gelir |
| 08 · Gözetimsiz çalışma | Özetten önce farkı incele. Komut çıktısını, CI sonucunu ve incelemeyi ayrı doğrula |
| 09 · Eklentiler | Prosedür birden fazla görevde fayda gösterirse sürümlü paketlemeyi değerlendir. Yüklemeden önce hook, ajan ve MCP bileşenlerini incele |

Bu dokümanın ilk teslimi uygulama rehberi ve kabul vakalarıdır. Skill, hook, eklenti ve otomasyon adayları pilot kanıtından sonra kendi kararlarıyla değerlendirilir. Claude'a özgü komutlar kullanılacağı zaman [Claude Code belgelerinden](https://code.claude.com/docs/) ilgili istemci ve sürüm için doğrulanır.
