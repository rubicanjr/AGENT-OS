# D-269 — Konsol girişinde ad=değer reddi

## Gerçek Durum (kanıta bağlı)
Taban `a8ea0a7` (`d-268-jwt`). **[ÖLÇÜLDÜ]** = Linux, uydurma değer. Windows, gerçek tarayıcı ve gerçek sağlayıcı: UNVERIFIED.

## KARAR ID
D-269 · Konsol isteğinde `api_key=...`, `password: ...`, `şifre: ...` biçimli değer reddedilir; `desk-Setup2024` gibi adlar artık reddedilmez.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız inceleme YAPILMADI.

## HEDEF
Ad=değer yazılan gizli değer günlüğe, alt sürece ve sağlayıcıya gitmesin. Sıradan görev metni reddedilmesin. `has_secret` kullanan diğer yollar değişmesin.

## KANIT
- `has_secret` = `mask_strict` metni değiştirdi mi; aralarında küme farkı yok (111.192 depo satırı + 24.009 sentetik metinde 0 fark) [ÖLÇÜLDÜ]. Ad=değer farkı `mask_secrets` ile `mask_strict` arasındadır.

| `has_secret` kullanan | Ne yapar | Bu kararda |
|---|---|---|
| `office_control.py:272` (`_gizli`) | İsteği 400 ile reddeder | `giris_gizli` kullanır |
| `agent_runner.py:26` (`guardrail_check`) | Yanıtı `credential_leak` ile engeller | Değişmez |
| `compaction_policy.py:71` | Sıkıştırmaz, `credential_present` | Değişmez |
| `privacy_log.py:27` (`detect`) | `strict` düzeyde engeller | Değişmez |

`mask_strict` ayrıca `agent_runner.py:39` ve `mask_value` içinde kullanılır; değişmez.

## TASARIM
1. **`redaction.giris_gizli`:** yalnız konsol girişi içindir. Dar küme (`has_secret`) + ad=değer.
2. **Ad:** ortak `_KEY` listesi + `parola`, `parolası`, `şifre`, `şifresi`, `sifre`, `API anahtarı`.
3. **Değer:** en az 6 karakter ve rakam, işaret ya da iki iç büyük harf içerir. Düz sözcük değer sayılmaz.
4. **Değer sayılmayanlar:** sayı, tarih, algoritma adı, `GEN-`/`D-NNN`, yer tutucu, `SABIT_AD`, dosya yolu, URL, `nesne.alan`, `authToken`.
5. **Düz yazı:** yalnız tırnaksız `ad: değer` biçiminde `Windows-11`, `TEST-01`, `PR#114` gibi adlar da geçer. `ad=değer` ve tırnaklı biçimde geçmez.
6. **`sk-` yanlış reddi:** bilinen sözcük (`desk`, `risk`, `task`...) + büyük harfle başlayan ad, toplam en çok 19 karakter ve sonda en çok 4 rakam ise anahtar sayılmaz. Yalnız konsolda geçerlidir.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/agent_runner.py`, `tools/compaction_policy.py`, `tools/privacy_log.py`, `office3d/`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: mevcut test değişmedi, yalnız yenisi eklendi.

## LIMIT + HEDEF
`D-269_allowlist.json` içindedir. LIMIT SUPERSESSION: `tools/redaction.py` 270 -> 320, `tools/test_gizli_girdi.py` 200 -> 215, `DECISION_LOG.md` 368 -> 372. `ci_regression.txt` tabanda ve sonda 40 satırdır; sınır 43'te kalır, artış yok.

## ARTEFAKT LISTESI
1. `tools/redaction.py` — `giris_gizli` ve kalıpları, G1–G3, B4.
2. `tools/office_control.py` — `_gizli` içinde tek çağrı ve import.
3. `tools/test_gizli_girdi.py` — S9–S11.
4. `scripts/ci_regression.txt` — `redaction` 45 -> 49, `test_gizli_girdi` 8 -> 11.
5. `scripts/office_verifier_d269.ps1` — D-139 şablonu.
6. `superagent/03_briefs/D-269_BRIEF.md`.
7. `superagent/03_briefs/D-269_allowlist.json`.
8. `superagent/03_briefs/D-269_REPORT.md`.
9. `superagent/04_docs_memory_context/qa_reports/D-269.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| G1 | 11 ad, 8 yazım biçimi, 4 uzunluk: hepsi yakalanır |
| G2 | Bilinen sözcüklü ad geçer; 20 karakter ve üstü bitişik anahtar geçmez |
| G3 | `has_secret` ve `mask_strict` değişmedi |
| B4 | 200 KB zorlayıcı girdiler 15 saniyenin altında |
| S9 | Emit, sohbet, commit ve genel görevde ret; günlük, alt süreç ve sağlayıcıya ulaşmaz |
| S10 | Düz metin geçer; `desk-Setup2024` içeren görev gönderilir |
| S11 | `agent_runner`, `compaction_policy`, `privacy_log` ad=değer için eskisi gibi |

## CAPABILITY GAPS
- [CAPABILITY_GAP: duz_sozcuk_parola] Yalnız küçük harften oluşan (`password=gizliparolam`) ya da 6 karakterden kısa değer reddedilmez.
- [CAPABILITY_GAP: ad_gibi_parola] `şifre: Ahmet-123` ve `şifre: ahmet7` düz yazıdan ayırt edilemez, geçer. `=` ile yazılırsa reddedilir.
- [CAPABILITY_GAP: ayracsiz_yazim] `şifrem Uydurma123` gibi ayraçsız yazım ve listede olmayan ad (`pin`, `kod`, `anahtar`) tanınmaz.
- [CAPABILITY_GAP: yanlis_ret] `token: iPhone15`, `token: RFC6749`, `token: gpt-6.2-sol` gibi metin reddedilir. Değer hiçbir yere yazılmadığı için kullanıcı metni değiştirip yeniden gönderir.
- [CAPABILITY_GAP: maskede_sk_adi] `desk-Setup2024` maskeleme yollarında maskelenmeye, `agent_runner` ve `compaction_policy` içinde anahtar sayılmaya devam eder.
- D-267'deki `komut_satiri`, `eski_kayit`, `bolunmus_deger` gap'leri geçerli.

## REDDEDILENLER
- `mask_secrets` kümesini ret için kullanmak: Türkçe adı tanımaz, yanlış reddi daha yüksektir.
- `has_secret`'ı genişletmek: `agent_runner`, `compaction_policy` ve `privacy_log` kararını da değiştirir.
- `sk-` istisnasını maskeye koymak: eski kalıbın yakaladığı değer beyansız açılır, D-261 kuralı bozulur.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
