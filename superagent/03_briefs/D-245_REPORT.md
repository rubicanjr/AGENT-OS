# D-245 REPORT — oturum iptali saglamlastirildi (D-244 r3 N-3..N-6)

## Gercek Durum (kanita bagli)
- N-3 kapandi: `revoke_all` damgayi silmeden once ve sonra yayinlar. Ilk yayin basarisizsa hicbir dosya silinmez, komut hata verir.
- N-4 kapandi: iptal denetimi varsayilan acik; kalici store ile kapatmak `ValueError`.
- N-5 kapandi: damga mtime'i her yayinda en az 2 sn ileri gider.
- N-6 beyan edildi: iptalden sonra ayni surecte acilan oturum bir sonraki restart'ta duser; komut ciktisi soyler.

## Degisen dosyalar
| Yol | Satir | SHA256 |
|---|---|---|
| `tools/office_control.py` | 699 | `763a1fe7d8c8ae0fcfe51aecb777d11730df531342c1236473477035c3f2c486` |
| `tools/office_pairing.py` | 324 | `22f0b7babdd499b08c595b3497d96b42e92a1d503a2c8e1e49db29ed5f80a24d` |
| `tools/test_pairing_store.py` | 369 | `9ad7b7ed769cf3ceba5e8dd29f438bfeadc576dada7f6001d061c3b92a0f7321` |
| `scripts/ci_regression.txt` | 29 | `2d3e22c2fcb946c5ed3b991b10869fcd133625ec0bc7891b538094815a858a71` |
| `scripts/office_verifier_d245.ps1` | 121 | `f45237a2565ed374d2a4b47d799e6cf7f180075ecc1cdaee386d2453cba059fb` |
| `superagent/03_briefs/D-245_BRIEF.md` | 78 | `61a9856b48dcbfbb3fec142eacb62d9ca2fa7a475d9428b119cd0c9489e9f91c` |
| `superagent/03_briefs/D-245_allowlist.json` | 39 | `de52c09e8fdbb62c63009d8898983ed0c8837ef91e294249fbe53d5d97e83f8e` |
| `superagent/03_briefs/D-245_PRE_REVIEW.md` | 93 | `4150037c3f67c0afccb51eae1e166ec3508c81c28cff0b39100c8b6502db3190` |

## Self-test (yerel, linux)
test_pairing_store 23/23 · office_pairing 24/24 · office_control 62/62 · test_office_pilot 42/42 · test_pilot_genel 26/26.
Mevcut testler degistirilmedi. Mutasyon: ilk yayin, ikinci yayin, mtime artisi ve varsayilan denetim ayri ayri bozuldu;
her birinde ilgili yeni test FAIL verdi.

## On-inceleme
`D-245_PRE_REVIEW.md` (deepseek, yuksek 0) uygulamadan ONCE alindi; yanitlari brief'te. O-3 gerekceli reddedildi (inode geri donusu).

## Final review (`e67aaa1`: yuksek 0, orta 0, dusuk 3)
- D-1 ACIK: `scripts/office_control_cors_test.py` token dizinini yamalamiyor; bu karar ona yalniz bir `lstat` ekler. Dosya allowlist disi.
- D-2 KABUL: damga mtime'i iptal basina en az 2 sn ileri gider, `--revoke-all` iki kez yayinlar; yalniz esitlik karsilastirilir.
- D-3 kapandi: QA dosyasi satir sonu ile biter.

## Gaps
- [CAPABILITY_GAP: iptal_damgasi_dosya_sistemi] — brief'te beyanli. Windows davranisi CI windows job'unda olculur.
- Paylar dar: `office_control.py` 1 satir, `test_pairing_store.py` 1 satir (T5, beyanli).

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 olculmeyen sayi yok · T5 pay beyanli · T6 verify kaydi yazilmadi; PASS yalniz CI ile.
Commit yalniz karar dalinda; merge, verify kaydi ve denetim yapilmadi. D-244 merge edildi (PR #99); `master` bu dala alindi.
