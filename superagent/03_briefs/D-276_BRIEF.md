# D-276 — Sağlayıcı metninin ekran kopyası maskelenir, reddedilen değer ekranda kalmaz

## Gerçek Durum (kanıta bağlı)
Taban `bcefc0e` (`d-269-ad-deger`). **[ÖLÇÜLDÜ]** = Linux, sahte sağlayıcı, uydurma değer. Windows ve gerçek sağlayıcı: UNVERIFIED.

## KARAR ID
D-276 · İkinci provanın Y-1 ve Y-3 bulguları.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız inceleme YAPILMADI.

## HEDEF
Sağlayıcının yazdığı gizli değer kartta ve Kabul/Ret penceresinde görünmesin. Konsolun reddettiği değer sohbet balonunda ve alanda kalmasın. Veri, günlük ve SHA256 bağı değişmesin.

## KANIT (taban satırları)
| Yol | Dosya:satır | Eski davranış [ÖLÇÜLDÜ, Chrome] |
|---|---|---|
| Özet yanıtı | `office_pilot.py:519` | Ham özet tarayıcıya gidiyor |
| Kart | `office3d_console.js:370` | `sk-`, JWT ve parola açık |
| Kabul/Ret penceresi | `office3d_console.js:468-470` | Aynı |
| İnceleme gerekçesi | `office_pilot_review.py:117`, `office3d_console.js:372` | Ham gerekçe; aynı sınıf olduğu için kapsama alındı |
| Sohbet balonu | `office3d_chat.js:134` | Ret sonrası değer duruyor |
| Görev metni alanı | `office3d_console.js:273` | Ret sonrası değer duruyor |

## TASARIM
1. **Maskeleme sunucuda:** ham değer tarayıcıya hiç gitmez; `office_control.py` değişmez.
2. **SHA256 ham metinden:** `detail()` önce ham özeti kartın SHA256'sı ile karşılaştırır, sonra kopyayı maskeler. Yanıttaki `summary_sha256` ham metnindir; Kabul/Ret onunla kapanır.
3. **Kalıp:** `redaction.mask_ekran` = `mask_secrets` (D-261, JWT dahil) + konsolun D-269 ad=değer kalıbı. `mask_secrets` tek başına `parola:` ve `şifre:` adlarını tanımaz. Yeni gizli değer kalıbı yok; iki yeni ifade yalnız değerin nerede bittiğini bulur.
4. **Bilinen anahtar:** servisin `DEVIN_API_KEY` değeri biçimi ne olursa olsun kapatılır.
5. **Bildirim:** yanıta yalnız değer kapatıldıysa `maskeli: true` eklenir. Ekran "gizli değer maskelendi" yazar. Değer yoksa yanıt ve metin bayt-aynıdır.
6. **Ret sonrası temizlik:** yalnız `message_contains_secret` yanıtında. Balon metni silinir; görev metni, commit mesajı ya da emit alanları boşalır. Kimlik alanı yalnız seçili kartın kendi kimliğini taşıyorsa korunur; rol seçili kartın rolüne döner. Yanıt gelmeden yazılan yeni metin silinmez. Ekran arada değişse de çalışır.
7. İnceleme oturumuna giden istek ham özeti taşımaya devam eder; bu veri yoludur, ekran değildir.

## DONDURULMUS
Allowlist dışındaki her yol; özellikle `tools/office_control.py`, `tools/office_stream.py`, var olan günlükler.

## TRAP LISTESI
T1-T16 (`TRAP_LIST.md`) geçerlidir. T9: mevcut test değişmedi.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `tools/redaction.py` 320->330, `tools/office_pilot.py` 870->880, `office3d/office3d_console.js` 770->780. Neden: üçü de sınıra 0-1 satır kalmıştı (INC-06).

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`tools/test_gizli_ekran.py`: E1 özet maskeli ve SHA256 ham, E2 kapanış ham SHA256 ile, E3 gizli değer yoksa bayt-aynı, E4 değişmiş metin yine `summary_mismatch`, E5 inceleme gerekçesi, E6 konsolun reddettiği değer ekranda kalmaz, E7 süre.
`scripts/office3d_d276_test.mjs`: Y1-Y9 ret sonrası temizlik, M1-M3 bildirim.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: tanimsiz_bicim]` Adı ve biçimi belli olmayan değer, düz sözcük parola (`parola: kedisever`) ve satırlara bölünmüş değer maskelenmez.
- `[CAPABILITY_GAP: fazla_maske]` `desk-Setup2024` gibi adlar ve belgedeki uydurma anahtar örnekleri de maskelenir. Operatör ham metni sağlayıcı ekranında görür.
- `[CAPABILITY_GAP: kontrol_anahtari]` Kontrol anahtarı biçiminden tanınmazsa özette kapatılmaz; `office_pilot.py` onu bilmez.
- `[CAPABILITY_GAP: gonderilmemis_metin]` Yalnız gizli değer reddinde silinir. Bağlantı kopuksa ya da istek başka nedenle düşerse sohbet balonu durur.
- `[CAPABILITY_GAP: metin_kaybi]` Ret sonrası görev metni alanının tamamı silinir; operatör metni yeniden yazar. Bilinçli veri kaybı: sunucu değerin yerini bildirmez.
- `[CAPABILITY_GAP: tanimsiz_bicim_cok_kelime]` Tırnaksız çok kelimeli değerde en çok ilk kelime maskelenir: `password=Kirmizi9 kedi masada` → `password=[ENV:REDACTED] kedi masada`. `parola: Kirmizi9 kedi masada` düz yazı sayılır ve hiç maskelenmez. Tırnaklı değer bütün kapanır.
- E-posta ve telefon maskelenmez; kapsam gizli değerdir.

## REDDEDILENLER
- Tarayıcıda maskelemek: kalıp JS'e kopyalanır ve ham değer yine tarayıcıya gider.
- Karta maskeli metnin SHA256'sını yazmak: kapanış kanıtı ham sonuçtan kopar.
- `mask_secrets`'ı genişletmek: günlük ve bellek yazan diğer yolları da değiştirir.

## CIKTI
Yama ve `D-276_REPORT.md`. Push, PR ve canlı deneme YAPILMADI.
