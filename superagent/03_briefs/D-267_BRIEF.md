# D-267 — Konsoldan girilen gizli değer günlüğe yazılmaz

Taban: `4909998` + D-264 yaması + `d-261-maskeleme` (`bce3ae8`). Satır numaraları D-264 yamalı tabana göredir.

## KARAR ID
D-267 · FULL_SECURE (korunan kontrol yolu).

## ROL
ARCHITECT + BUILDER: Devin. Bağımsız inceleme zorunlu, uygulamadan önce YAPILMADI. Merge operatörün.

## HEDEF
Konsoldan gelen istekte anahtar biçimli bir değer varsa istek hiçbir yere yazılmadan ve hiçbir yere gönderilmeden reddedilir.

## KANIT
Uydurma değerlerle, gerçek HTTP servisiyle ölçüldü. Git ve sağlayıcı sahtedir.

| Konsoldaki alan | Sunucudaki yer | Bugün değer nereye gidiyor |
|---|---|---|
| `emit` görev, eylem, ayrıntı | `office_control.py:188-196` | Günlük, `/events`, HTTP yanıtı |
| `commit` mesajı | `office_control.py:197-207` | Git geçmişi |
| Sohbet metni | `office_control.py:212-228` | Git geçmişi ve HTTP yanıtı (`commit mesaj ...`); diğer sohbette yazılmaz |
| Genel görev metni | `office_control.py:295,352`, `office_pilot.py:667,705` | Sağlayıcı ve `pilot-metin` dosyası; günlüğe yalnız özeti |
| Kapanış kanıtı (`evidence_ref`) | `office_pilot.py:171` | Günlük, `/events`, makbuz dosyası, HTTP yanıtı |

Diğer alanlar serbest metin taşımaz: rol, durum ve modül kapalı listedir; karar kimliği, SHA ve oturum kimliği kalıba uymak zorundadır; ACU sayıdır.

## TASARIM
1. `run_intent` başında `_gizli(body)`: istekteki her metin (iç içe olanlar dahil) `redaction.has_secret()` ile denetlenir. Onay, günlük, alt süreç ve sağlayıcıdan öncedir; onaylı ikinci istekte de çalışır.
2. Biçimi tanınmasa da servisin bildiği iki anahtar aranır: kontrol anahtarı ve `DEVIN_API_KEY` (en az 8 karakter).
3. `approval` ve `detail_nonce` taranmaz. Sunucunun ürettiği rastgele değerlerdir; 2 milyon örnekte 191'i tesadüfen `sk-...` biçimine benzedi.
4. Yanıt: 400, var olan `message_contains_secret` kodu ve `tail` alanında ne yapılacağı. Değer yanıta, günlüğe ve servis çıktısına konmaz. Konsol `tail`'i zaten gösterir; sohbet yalnız bu kodda gösterir.
5. Kalıp kopyalanmadı. `tools/redaction.py` yoksa kontrol servisi açılmaz; D-261 önce ya da birlikte merge edilmelidir.

## DONDURULMUS
Allowlist dışındaki her dosya; özellikle `redaction.py`, `office_stream.py`, `office_pilot*.py`, `ofis_guncelle.py`, var olan günlükler.

## TRAP LISTESI
T1-T16 geçerlidir. Özellikle T4, T5, T6, T9.

## LIMIT + HEDEF
Sınırlar allowlist'tedir. LIMIT SUPERSESSION: `office_control.py` 785->800, `ci_regression.txt` 38->42, `ci_protected_paths.txt` 54->56. Neden: denetim 15 satır; listelere D-261 ve D-264 satırları da girer.

## ARTEFAKT LISTESI
Allowlist'teki `unfrozen` yolları.

## SELF-TEST LISTESI
`tools/test_gizli_girdi.py`: S1 emit, S2 commit ve sohbet, S3 genel görev, S4 kapanış kanıtı, S5 onaydan sonra değişen gövde ve iç içe değer, S6 servisin kendi anahtarları, S7 yanlış ret, S8 eski günlük.
`scripts/office3d_d267_test.mjs`: K1 konsol metni, K2 sohbet metni, K3 diğer hatalar.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: tanimsiz_bicim]` `has_secret` dar kümedir. JWT (`eyJ...`) ve `api_key=...` reddedilmez. JWT bugünkü gibi günlüğe girebilir. Kalıp D-261'e eklenirse bu yol kendiliğinden kapanır.
- `[CAPABILITY_GAP: komut_satiri]` `office_stream.py --emit` doğrudan çalıştırılırsa denetim yoktur; yalnız konsol isteği denetlenir.
- `[CAPABILITY_GAP: eski_kayit]` Eskiden girmiş değer günlükte ve `/events`'te görünmeye devam eder. Kimliği böyle olan eski görev konsoldan ilerletilemez.
- `[CAPABILITY_GAP: ekran]` Sohbet kutusuna yazılan metin, gönderilmeden önce o sekmenin sohbet geçmişinde görünür; sayfa yenilenince silinir.
- `[CAPABILITY_GAP: bolunmus_deger]` İki alana bölünmüş anahtar tanınmaz.

## REDDEDILENLER
- Maskelemek: kartın özet (SHA256) bağını bozar ve operatör değerin değiştiğini fark etmez.
- Denetimi her alanın yanına koymak: yeni alan eklendiğinde unutulur.
- Geniş kümeyi (`mask_secrets`) ret için kullanmak: "token: 1a2b3c" gibi düz metni reddeder.

## CIKTI
Yama ve `D-267_REPORT.md`. Commit, PR ve canlı deneme bu işin dışındadır.
