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
| `tools/office_control.py` | 699 | `a410c50a546aa6ca3fad4f2358ff1182350a6547c5a8741cd7d9dda388033b0f` |
| `tools/office_pairing.py` | 282 | `3261f37e3f7625fa70fe99e29a34ae019ea108ddf339ec9a26a75bd68272cd4f` |
| `tools/test_pairing_store.py` | 308 | `883625d7061afef9cd1a8db0ec9c3253bc92cbe43f068f2554356da200a26721` |
| `scripts/ci_regression.txt` | 29 | `5d0c79bd0d33b32818460f57663da9b625f95a5ce2d1d743f3ecfb0c49ea30a4` |
| `scripts/office_verifier_d244.ps1` | 121 | `a7ddfdc9dc853a720073ab886b61a37921953df86e17a869ac1ec2f9958b8da0` |
| `superagent/03_briefs/D-244_BRIEF.md` | 102 | `fdb2b6e6fb80327c68350ae4318f6b5737a572d9699a741aaebaddfe5864e5ba` |
| `superagent/03_briefs/D-244_allowlist.json` | 39 | `7b2ebbbd54e714873eb3ddc0e761933822b36411409e8b69df78506f4beaa692` |
| `superagent/03_briefs/D-244_PRE_REVIEW.md` | 133 | `cdd05e40a6480086ff976fb6b7416433b900a699a353ee1c18350c4db8cfc282` |

- `office_pairing.py`: `store_key`, `load_store_key`, `--revoke-all`. Limit 290.
- `office_control.py`: `_persist(tok, path=None)`, `_private_file`, `--serve` baglantisi, pilot-pencere index'i. Limit 700, PAY 1.
- `test_pairing_store.py`: 11 -> 18 test. Limit 330.

## Self-test (yerel, linux)
test_pairing_store 18/18 · office_pairing 24/24 · office_control 62/62 · test_office_pilot 42/42 · test_pilot_genel 26/26.
Mevcut testler degistirilmedi. Yeni testler kusuru yakaliyor: `--serve` baglantisi, pencere index'i ve `os.link` ayri ayri
geri alindiginda sirasiyla R1, R8 ve R10 FAIL verdi; acik-servis iptal denetimi kaldirildiginda R7 FAIL verdi.

## On-inceleme
`D-244_PRE_REVIEW.md` (deepseek, yuksek 0) uygulamadan ONCE alindi; yanitlari brief'te.

## r1 review duzeltmeleri (`64fc64b`: yuksek 0, orta 2, dusuk 3)
- O-2: acik servis `pairing.key` silindigini oturum denetiminde gorur ve tum oturumlari aninda dusurur.
- O-1: restart artik iptal araci degil; yerine tek adimli `--revoke-all` gecti. Kalan etki operator notunda beyanli.
- D-1 tek `os.stat` · D-2 uyari "yazilamadi" ile "guvenilir degil"i ayirir · D-3 port yeniden denemesi, baglanti hemen kapanir.

## Operator notu
- Tum oturumlari kapatmak: `python tools/office_pairing.py --revoke-all`. Servis acikken de aninda gecerlidir; sonra
  `OFIS_AC` ile yeniden baglanilir. Yalniz `pairing_sessions.store` dosyasini silmek acik oturumu DUSURMEZ.
- `AGENT_OS_TOKEN_DIR` OneDrive gibi senkron bir klasore yonlendirilmemeli: anahtar kalicidir.
- Davranis degisikligi: calinan oturum artik restart'la kapanmaz; bosta 8 saat, en cok 7 gun yasar.

## Gaps
- [CAPABILITY_GAP: tarayici_restart_olcumu] — konsolun kendiliginden donusu aktivasyonda gozle dogrulanacak.
- Windows ACL ve `os.link` yolu yerelde olculmedi; CI windows job'u olcer.
- `office_control.py` payi 1 satir (T5): sonraki degisiklikten once sikistirma ya da bolme gerekir.

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 olculmeyen sayi yok · T5 pay 1, beyanli · T6 verify kaydi yazilmadi; PASS yalniz CI ile.
Commit yalniz karar dalinda; merge, verify kaydi ve denetim yapilmadi.
