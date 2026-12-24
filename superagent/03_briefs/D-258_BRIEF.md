# D-258 — Kilitlenen pilotu eksik kaydı tamamlayarak açma

## Gerçek Durum (kanıta bağlı)
Taban `d-252-pilot-kurtarma` @ `a3d583f` (PR #109, henüz merge edilmedi). D-258, #109'dan sonra merge edilir. **[ÖLÇÜLDÜ]** = Linux, geçici günlük, sahte sağlayıcı. CI, Windows ve gerçek sağlayıcı kanıtı **değildir**.

## KARAR ID
D-258 · Pilot kilit kurtarma aracı.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER ve gerçek günlükte kurtarma: operatör. FULL_SECURE: bağımsız ön inceleme YAPILMADI.

## HEDEF
Ofis, rezervasyon (`.claim`) ya da kapanış makbuzu yazıldıktan sonra ama günlük satırından önce ölürse pilot her okumada hata verir. Operatör tek komutla nedeni görür, ekrandaki duruma bağlı onayla **eksik kaydı tamamlar**.

## KANIT
| No | Bulgu | Kaynak (`tools/office_pilot.py`) |
|---|---|---|
| K-1 | Claim, `SCHEDULED` satırından ve POST'tan önce yazılır | `_gonder`, `submit` |
| K-2 | Satırı olmayan claim her okumayı `orphan_claim` ile durdurur | `scan` |
| K-3 | Makbuz, kapanış satırından önce yazılır; satırsız makbuz her okumayı durdurur | `close_task`, `close_task_review`, `scan` |
| K-4 | Kilitli pilotta `locked()` geçmez, çünkü içinde `scan` koşar | `locked` |
| K-5 | POST yapılıp satır sonradan kaybolursa disk görüntüsü aynıdır [ÖLÇÜLDÜ, K2] | `test_pilot_kilit.py` |

K-5 nedeniyle araç "gönderilmedi" demez. Kart `submission_uncertain` olur; son kararı operatör sağlayıcı kaydına bakarak verir.

## TASARIM
**Komutlar.** Argümansız çalışma yalnız teşhistir. `--kurtar <ONAY SHA>` yazar. Çıkış: 0 kilit yok ya da tamamlandı, 1 kurtarılabilir, 3 reddedildi, 2 kullanım.

**Onay.** ONAY SHA; günlüğün, bütün claim ve makbuzların içeriğine, eklenecek baytlara ve kayıtlara bağlıdır. `--kurtar` kilidi alır, durumu baştan hesaplar; SHA farklıysa yazmaz. `office_pairing` onayı kullanılmadı: o onay tarayıcı oturumunun belleğindedir ve kilitli pilotta kart okunamadığı için konsol akışı başlamaz. Bu onay süreye değil **duruma** bağlıdır; durum değişmedikçe eskimez.

**Kilit.** `pilot.LOCK` + `pilot.lock_file` + aynı dosya denetimi; `locked()` ile aynı sıra. Yeni kilit yok.

| Kilit | Yapılan |
|---|---|
| Rezervasyon, tam | Dosyaya dokunulmaz. `SCHEDULED/pending` ve `ON_HOLD/submission_uncertain` eklenir |
| Rezervasyon, boş veya yarım | Var olan baytlar korunur, yalnız sona eklenir; sonra aynı iki satır |
| Kapanış makbuzu, tam | Makbuzdaki karar aynen kapanış satırı olur |
| Kapanış makbuzu, yarım | **Reddedilir** (`makbuz_yarim`) |
| Yarım günlük satırı | **Reddedilir** (`yarim_satir`), kapsam dışı |

**Yarım rezervasyonda alanlar.** GEN-R'de SHA ana karttan alınır. Diğerlerinde eksik haneler 0 ile doldurulur; bu gerçek SHA değildir ve teşhis bunu yazar. GEN soru metni diskte yoksa `report` sabit "bilinmiyor" özetidir.

**Diğer retler.** Günlük yok/bozuk, birden çok sahipsiz kayıt, tanınmayan claim adı veya içeriği, son satırdan eski claim, başka açık kart, kopuk inceleme bağı, okunamayan dosya, açık bulut eşitlemesi. Önerilen sonuç yazılmadan önce bellekte gerçek `scan`'den geçer.

**İz.** Yazmadan önce `token_dir()/pilot-kurtarma/<journal_id>/` altına eski claim içeriği, günlük özeti, onay SHA'sı ve durumlar yazılır; makbuzlarla aynı ACL/izin yolu. İz yazılamazsa günlüğe dokunulmaz. Görev metni, anahtar ve yerel yol yazılmaz.

**Önceki taslaktan sapmalar.** (1) Yarım makbuz artık taşınmaz, reddedilir. (2) Yarım claim değiştirilmez, sona eklenir. (3) `--durum` yerine argümansız çalışma. (4) `ofis_servis.pilot_stream` çağrılmaz, çünkü eksik günlüğü oluşturur; aynı `agentos.pilot` ayarı salt okunur.

**D-254 ile çakışma.** Ortak ürün dosyası yok. Yalnız ortak listeler (`ci_regression.txt`, `ci_protected_paths.txt`), kılavuz ve DECISION_LOG satırlarında metin birleşmesi gerekebilir.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `office_pilot.py`, `office_control.py`, `office_pilot_kurtarma.py`, `office_pairing.py`, konsol ve mevcut test dosyaları.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T4: ölçülmeyenler aşağıda etiketli.

## LIMIT + HEDEF
Limitler `D-258_allowlist.json` içindedir. Kılavuz 100→125 ve DECISION_LOG 358→362 LIMIT SUPERSESSION'dır.

## ARTEFAKT LISTESI
1. `tools/office_pilot_kilit.py` — araç.
2. `tools/test_pilot_kilit.py` — K1–K15.
3. `scripts/ci_regression.txt` — tek satır (`test_pilot_kilit 15`).
4. `scripts/ci_protected_paths.txt` — iki satır.
5. `scripts/office_verifier_d258.ps1` — D-139 şablonu.
6. `superagent/10_operations_runbooks/D-210_PILOT.md` — operatör adımları.
7. `superagent/03_briefs/D-258_BRIEF.md`.
8. `superagent/03_briefs/D-258_allowlist.json`.
9. PR sırasında: ön inceleme, rapor, bağımsız inceleme, QA, inceleme kaydı, DECISION_LOG satırı.

## SELF-TEST LISTESI
Hepsi `python3 -B tools/test_pilot_kilit.py --self-test`; beklenen 15 OK, çıkış 0.

| Test | Beklenen |
|---|---|
| K1 | GEN, D205, GEN-R × boş, yarım, tam, `\r\n` claim: hepsi belirsiz karta döner, eski baytlar korunur, POST 0 |
| K2 | Belirsiz kart yeni görevi engeller, kapanınca açar; kaybolan satırda toplam POST 1 kalır |
| K3 / K4 | Tam makbuz kararı aynen geçer / yarım veya değişmiş makbuz reddedilir |
| K5 / K6 | Günlük retleri / claim retleri; hiçbir bayt ve zaman değişmez |
| K7 | Eşitleme açıkken ret, git çağrısı yok |
| K8 | Durum değişince eski onay reddedilir; ikinci çalıştırma yazmaz |
| K9 | Teşhis hiçbir dosyanın baytını veya zamanını değiştirmez |
| K10 | Her yazma adımının öncesi ve sonrasında hata; ikinci çalıştırma tamamlar |
| K11 | Çıktı ve izde görev metni, anahtar, yerel yol yok |
| K12 | Canlı gönderim ve D-252 bekçisiyle yarış |
| K13 | Ayar yoksa veya dizin yoksa ret; dizin oluşturulmaz |
| K14 | Gerçek ACL yolu, iki kopya aynı anda; Windows'ta claim başka süreçte kilitli |
| K15 | Gerçek `main()` servisi ve bekçi açıkken kurtarma |

**Windows süresi.** K14 dışındaki testler aracın süreci içinde ACL adımını sahte koşar. PowerShell sayısı: K14'te 12, K15 servisinin açılışında en çok birkaç [ÇIKARIM]. Toplam süre 30 sn altında [ESTIMATED]; Windows'ta ölçülmedi.

**Allowlist `tests`.** `ci_gate.py` listede en az bir regresyon modülü ister (D-235 G-9); `ci_verify.ps1` ise regresyon listesindeki her modülü zaten koşar. İki kural birlikte sağlanamaz. Bu yüzden yalnız `office_stream` (Linux'ta 61 ms) yazıldı; pilot testleri yazılmadı.

## CAPABILITY GAPS
- [CAPABILITY_GAP: yarim_gunluk_satiri] Yarım satır açılmaz. Kurtarma kendi satırını yazarken ölürse de bu durum oluşur.
- [CAPABILITY_GAP: yarim_makbuz] Yarım makbuz pilotu kilitli bırakır; bu araçta çıkış yolu yok.
- [CAPABILITY_GAP: esitleme_tespiti] Eşitleme yalnız aracın kendi ortam değişkeninden anlaşılır. Değişkensiz pencerede servisin eşitleme açık çalıştığı görülemez.
- [CAPABILITY_GAP: windows_olcumu] ACL, `LockFileEx`, paylaşım kilidi ve süre yalnız CI `windows` işinde ölçülebilir.
- Günlük dosyasının kopyası veya geri yüklenmesi claim zamanını değiştirebilir; `claim_eski` denetimi bu yüzden kesin kanıt değildir.

## REDDEDILENLER
- Claim'i silmek veya kenara almak: aynı görev yeniden gönderilebilir (operatör kararı).
- Servis açılışında otomatik onarım; konsola düğme; sağlayıcıda arama (S10); eşitleme açıkken kurtarma (D-253).

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
