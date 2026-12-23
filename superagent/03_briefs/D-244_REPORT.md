# D-244 REPORT — oturum index'i token'dan bagimsiz kalici anahtara baglandi

## Gercek Durum (kanita bagli)
Kontrol servisi yeniden baslayinca konsol oturumu yasar. Gercek `--serve` sureciyle olcum (linux VM):

| Adim | `f5c3425` | D-244 |
|---|---|---|
| pair, sonra /intents | 200, 200 | 200, 200 |
| servis restart (token degisti) -> ayni oturumla /intents | 401 | 200 |
| store silindi, servis acik | 200 | 200 |
| store silindi + restart | 401 | 401 |

Olcum adimlari: gecici `AGENT_OS_TOKEN_DIR`, `office_control.py --serve --port <bos>`, `POST /pair`, `GET /intents`,
sureci durdur, yeniden baslat, `GET /intents`. Ayni akis kalici test: `test_gercek_servis_restart`.

## Degisen dosyalar
| Yol | Satir | SHA256 |
|---|---|---|
| `tools/office_control.py` | 699 | `4393e9ce084f1a6a48de394b474f63c80e3f2cd8b16975f947563d241b5083a1` |
| `tools/office_pairing.py` | 278 | `87825930fb8880f250445183cfab33556b86ab4b732e968c6b92bfae5caeff09` |
| `tools/test_pairing_store.py` | 289 | `7043ecb032ff01549e87c1369a3e4ce411625d5a95a4528f22f491dd69e1d5a5` |
| `scripts/ci_regression.txt` | 29 | `9e836ef9d0493ae63619d775a130f46a2153fd2c19e26c6592942c6e1b843f5c` |
| `scripts/office_verifier_d244.ps1` | 121 | `a7ddfdc9dc853a720073ab886b61a37921953df86e17a869ac1ec2f9958b8da0` |
| `superagent/03_briefs/D-244_BRIEF.md` | 103 | `e33a7d8e03375463704580f112b94e68b427f659ec441df97e5c01ad69e24987` |
| `superagent/03_briefs/D-244_allowlist.json` | 39 | `7b2ebbbd54e714873eb3ddc0e761933822b36411409e8b69df78506f4beaa692` |
| `superagent/03_briefs/D-244_PRE_REVIEW.md` | 133 | `cdd05e40a6480086ff976fb6b7416433b900a699a353ee1c18350c4db8cfc282` |

- `office_pairing.py`: `store_key`, `load_store_key`, `--revoke-all`. Limit 290.
- `office_control.py`: `_persist(tok, path=None)`, `_private_file`, `--serve` baglantisi, pilot-pencere index'i. Limit 700, PAY 1.
- `test_pairing_store.py`: 11 -> 17 test. Limit 330.

## Self-test (yerel, linux)
test_pairing_store 17/17 · office_pairing 24/24 · office_control 62/62 · test_office_pilot 42/42 · test_pilot_genel 26/26.
Mevcut testler degistirilmedi. Yeni testler kusuru yakaliyor: `--serve` baglantisi, pencere index'i ve `os.link` ayri ayri
geri alindiginda sirasiyla R1, R8 ve R10 FAIL verdi.

## On-inceleme
`D-244_PRE_REVIEW.md` (deepseek, yuksek 0) uygulamadan ONCE alindi; yanitlari brief'te.

## Operator notu
- Tum oturumlari kapatmak: servisleri durdur, `python tools/office_pairing.py --revoke-all`, `OFIS_AC` ile ac.
  Servis acikken calistirmak acik oturumu DUSURMEZ.
- `AGENT_OS_TOKEN_DIR` OneDrive gibi senkron bir klasore yonlendirilmemeli: anahtar kalicidir.
- Davranis degisikligi: calinan oturum artik restart'la kapanmaz; bosta 8 saat, en cok 7 gun yasar.

## Gaps
- [CAPABILITY_GAP: tarayici_restart_olcumu] — konsolun kendiliginden donusu aktivasyonda gozle dogrulanacak.
- [CAPABILITY_GAP: acik_serviste_toplu_iptal] — ayri karar konusu.
- Windows ACL ve `os.link` yolu yerelde olculmedi; CI windows job'u olcer.
- `office_control.py` payi 1 satir (T5): sonraki degisiklikten once sikistirma ya da bolme gerekir.

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 olculmeyen sayi yok · T5 pay 1, beyanli · T6 verify kaydi yazilmadi; PASS yalniz CI ile.
Commit yalniz karar dalinda; merge, verify kaydi ve denetim yapilmadi.
