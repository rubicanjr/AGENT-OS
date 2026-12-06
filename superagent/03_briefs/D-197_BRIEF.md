# D-197 — Fleet ne zaman bağlı bir işi atayabilir?

## KARAR ID
D-197 · FULL_SECURE · Faz A (bağımsız ön inceleme girdisi). Ürün kodu ve ürün testleri henüz yazılmayacak.

## ROL
ARCHITECT kapsamı ve ölçümü hazırlar. Yetkili, yazardan bağımsız inceleyici tehditleri ve kabul koşullarını değerlendirir. BUILDER ancak olumlu ön karar ve etkin ürün izin listesi **birlikte** varsa başlar. GitHub Actions doğrular; veto ve merge operatördedir.

## HEDEF
A → B, “B ancak A kabul edilirse atanabilir” demektir. İşçinin başarı mesajı, bilinmeyen önkoşul veya bağımlılık döngüsü B'yi açmamalı. Geçerli kanıtla B'nin bir kez atanabilmesi de aynı sözleşmenin parçasıdır. Bir işçiyi gerçekten çalıştırmak bu kararın hedefi değil.

## KANIT
Bulut tabanı `3d8b332154f945a06f84d9b72ac9a4330dabc5c3`: uzaktaki master ve stable aynı; yerelin bildirdiği `f48c745` ile Git ağaç kimliği de aynı (`e736e83d38284586b159613a46e2dab728e3dcc8`). Bu, Windows'taki commit edilmemiş dosyalar hakkında iddia değildir.
Karar seçimi: taban karar defteri ve brief'leri, çalışma ağaçları (D-190..192), açık PR'lar (D-193..196) ve uzak dal adları karşılaştırıldı. Faz geçişinde `git fetch origin`, `git merge-base --is-ancestor origin/master HEAD`; taban ilerlediyse inceleme girdisini yenile. Geçmişi yeniden yazma; gerekirse yalnız bu bulut dalında `git merge origin/master` ve delta inceleme.

| Ölçüm (`Fleet(root=None)`, yalnız sentetik kayıtlar) | Tabanda gözlenen |
|---|---|
| A atanmış, B A'ya bağlı; yalnız A için `worker_done(succeeded)` | Önce B `pending`; sonra A `completed`, B `ready`; B'nin ilk `dispatch` çağrısı 1 atama yarattı. |
| Tek önkoşul `T-9999`, böyle bir görev yok | `ready`, atama sayısı +1. |
| Birbirine bağlı iki görev; birine durum/atama sorgusu | `RecursionError`, atama yok; kontrollü ret de yok. |
| Bağımsız kök; ayrıca başarısız A'nın çocuğu | Kök atandı; başarısız A'nın çocuğu `pending` kaldı ve atanmadı. |

`tools/fleet.py:79` durum türetir; olmayan kimlikleri atlar. `tools/fleet.py:97` bu sonuca göre atar. `tools/fleet.py:130` işçi mesajından başarı olayı da yayımlar. Yalnız durum adını değiştirmek bu ikinci başarı sinyalini düzeltmez.
Mevcut 16 Fleet self-test'i geçti (exit 0); F16 (`tools/fleet.py:265`) dosyasız demodan özellikle `completed` bekliyor. `tools/agent_runner.py:191` aynı demoyu gösteriyor. Geçerli **doğrulanmış teslim** için mevcut Fleet giriş noktası yok; yukarıdaki kök kontrolü böyle bir teslim değildir.

## DONDURULMUS
Bu PR'da yalnız aşağıdaki üç Faz A yolu açık. Özellikle Fleet, CI, regresyon eşikleri, karar defteri, inceleyici defteri, ofis günlüğü ve Windows klasörü değişmeyecek. İzin listesinde gelecekteki bir yolun yazma yetkisi yoktur.

## TRAP LISTESI
T1/T5: izin dışı yol yok, limitlerde pay var. T4/T6/T10: CI ve bağımsız görüş üretilmez. T7/T16: gerçek günlük, token, pano kullanılmaz. T9: başarıyı yanlış tanımlayan F16 **silinmez**; demo için doğru bekleme durumunu ve gerçek kabul için ayrı olumlu vakayı sınar. T1–T16 geçerli.

## LIMIT + HEDEF
Faz A: brief ≤100 (hedef ≤85), izin listesi ≤35 (hedef ≤30), verifier ≤120 (şablon 113). Bugün ürün değişikliği: 0 satır.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-197_BRIEF.md` — karar, gözlemler, inceleme ve test matrisi.
2. `superagent/03_briefs/D-197_allowlist.json` — Faz A'nın makinece uygulanan dosya sınırı.
3. `scripts/office_verifier_d197.ps1` — `scripts/office_verifier_d139.ps1` ile sadece karar kimliği farklı; yeni denetim mantığı yok.

**Önerilen Faz B farkı (şimdi etkin DEĞİL):** Tek ürün yolu `tools/fleet.py`; üç davranış, demo, olay semantiği ve aynı modülün self-test'i. Alt grafiği dolaşırken etkin yol ve tamamlanmış düğümleri ayır; ortak ata döngü değildir. Bilinmeyen kimliği “yok sayma”; atama da aynı kararı kullanmalı. Ret nedeni okuma/atama çağrısında gözlenebilir olmalı, yeni atama olgusu yazılmamalı.

İşçi ile doğrulayıcının girişleri ayrılmalı: işçi mesajı yalnız “sonuç bildirildi” olgusudur. Başarılı kabulün kaynağı, işçinin yazamadığı ve koordinatörün önceden belirlediği bağımsız doğrulayıcıdır; bağlanan alanlar görev, güncel atama/deneme, repo ve taban, izinli değişikliğin yolu ve özeti, çıktı revizyonu, sabit kabul testinin kimliği ve sonucudur. İşçiden gelen `verified=true`, dosya yolu, özet veya test çıktısı tek başına kabul edilmez. Kitaplık düzeyinde test girdisi canlı yetki değildir.

Faz B izin daraltması ve teslimde ayrıca kararın raporu ile 8 kriterli QA self-report kapsamlanır; inceleme/verify kayıtları ve kapanış satırı yalnız ilgili rollerindir. Güvenilir kanıt kaynağı bu sınırda tanımlanamıyorsa olumlu teslim taklit edilmez; kapsam genişletilmeden DUR.

## SELF-TEST LISTESI
Taban gözlemleri yukarıdadır. Aşağıdakiler uygulanacak testlerin sözleşmesidir, geçen ürün testleri değildir. Ön incelemeden sonra aynı kabul testlerini önce tabana, sonra değişikliğe uygula; eksik bir API'nin import hatası amaçlanan kırmızı kanıt değildir.

| Vaka | Beklenen ve ölçülecek sonuç |
|---|---|
| R1 · Dosyasız başarı, sonra mesaj tekrarı veya ACK | A kabul edilmedi; kabul anlamında başarı olayı yok. B için atama ve `task.dispatched` sayısı 0. Başarısız işin çocuğu da bekler. |
| R2 · B'de bilinmeyen kimlik; ayrıca arada bir düğüm ve geçerli başka bir önkoşul | B hazır değil. Eksik kimlik teşhis edilebilir; liste sırası veya geçerli kardeş atamayı açmaz. |
| R3 · Kendine döngü, iki düğümlü döngü ve bu döngüye bağlı dış görev | İstisna taşmadan kontrollü ret ve döngü nedeni; 0 atama. Döngü dışı hazır görev çalışabilir. |
| R4 · Yanlış görev/deneme, eski taban/çıktı, izin dışı veya boş değişiklik, değiştirilmiş test, farklı dosyanın yeşili | Her alan tek başına değiştirilir; A kabul edilmez, B'ye 0 atama. İşçi mesaj gövdesindeki “kanıt” yetki yaratmaz. |
| R4a · Doğru teslim, farklı kaynak | İki eş başlangıçta görev, deneme, repo, taban, yol, çıktı baytları/revizyonu ve test sonucu aynıdır. İşçi doğru sonucu kendi kanalından bildirince A için 0 kabul olayı, B için 0 atama. Diğer koşuda önceden belirlenmiş bağımsız doğrulayıcı aynı baytları aynı sabit testle kendisi ölçünce A için tam 1 kabul olayı; tek önkoşulu A olan B atanabilir. Kaynağı mesajdaki rol adı değil güvenilen yürütücü ayırır; ayrım gösterilemiyorsa test geçti denmez. |
| R5 · Geçerli teslim; ortak ata A, A'ya bağlı C ve D, ikisine de bağlı B | Her atama denemesi **B** içindir. A ve C kabul edilmiş, D bekliyor → 0 atama. Ayrı eş başlangıçta A ve D kabul edilmiş, C bekliyor → 0 atama. A, C ve D kabul edildiğinde B hazır; ardışık iki atama isteğinde B için toplam 1 `task.dispatched`. Bağımlılık listesinin sırasını ters çevirince sonuçlar değişmez. |
| R5'in olumlu girdisi | Her kabulde sabit test bozuk tabanda beklenen nedenle kırmızı, teslim edilen gerçek baytlarda yeşil olmalı; doğrulayıcı sonucu güncel denemeye bağlamalı. Olgu listesine elle “kabul” eklemek veya sahipsiz/mock onay kullanmak olumlu kontrol değildir. |
| R6 · Veto açıkken geçerli kanıt; ayrıca yinelenen kabul | Veto varken sıfır atama. Aynı kabulün tekrar işlenmesi ikinci atama veya ikinci kabul olayı üretmez. |

**İnceleyicinin kararı:** (1) İşçi kendi çıktısını hangi sınır nedeniyle kabul ettiremiyor? (2) Eksik veya döngülü grafikte tüm atama yolları kapanırken geçerli elmas grafiği ilerliyor mu? (3) R5'in olumlu kanıtı R4'ün reddettiği girdilerden gerçekten bağımsız mı? Her cevap için bu PR'ın güncel SHA'sı, karşı örnek ve gerekçe istenir. Karar kaynağı, kimliği ve kapsamı doğrulanamıyorsa Faz B başlamaz.

## CAPABILITY GAPS
`[CAPABILITY_GAP: yetkili_bagimsiz_on_inceleme]` Bu metin inceleme isteğidir, sonucu değildir. `[CAPABILITY_GAP: fleet_dogrulanmis_teslim]` Taban başarı mesajını kabulden ayırmıyor. Üründe gerçek worker veya güvenilir teslim doğrulayıcısı kurulduğu iddia edilmez.

## REDDEDILENLER
Worker kurulumu, uzaktaki sağlayıcı, zamanlayıcı, pano, D-190, D-191, önceki tasarım PR'larının değiştirilmesi, otomatik merge ve karar kapısının gevşetilmesi kapsam dışı.

## CIKTI
Faz A PR'ı üzerinde ön inceleme istenir; karar kapanmadığı için kapanış satırı yazılmaz. Son CI denemesi ayrı raporlanır. İnceleme, revizyon ve etkin izin listesi doğrulanmadan ne ürün koduna geçilir ne de “düzeltildi” denir.
