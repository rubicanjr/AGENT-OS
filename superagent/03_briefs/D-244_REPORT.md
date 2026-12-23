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
| `tools/office_control.py` | 699 | `c286892aac050d8ca6b9bac5696ff8b6dbeaf1ac010538ecedcf0af137f9aa3a` |
| `tools/office_pairing.py` | 307 | `877806427e77a7772cbbb06cdbf3ab776b3fcb0ad077094c3f9e5cb9bab12586` |
| `tools/test_pairing_store.py` | 324 | `74ae8cf04412dfb32b0263b4a8bdb90991156b356aff049e29c8b4e331a275b8` |
| `scripts/ci_regression.txt` | 29 | `8ba7e42e16048f77da9d25efdfb0518b1eba7e3984fbc55e1769c6c193ec9701` |
| `scripts/office_verifier_d244.ps1` | 121 | `a7ddfdc9dc853a720073ab886b61a37921953df86e17a869ac1ec2f9958b8da0` |
| `superagent/03_briefs/D-244_BRIEF.md` | 103 | `6dda339e918f8a9e31254e3a45d84aaeff108e60ba35f5e5fc800f86b3b433e8` |
| `superagent/03_briefs/D-244_allowlist.json` | 39 | `f8a0b822169be455f450a8d1589599bd2c7b8e1015807588b3a6a1f59a2485d9` |
| `superagent/03_briefs/D-244_PRE_REVIEW.md` | 133 | `cdd05e40a6480086ff976fb6b7416433b900a699a353ee1c18350c4db8cfc282` |

- `office_pairing.py`: `store_key`, `load_store_key`, `--revoke-all`. Limit 320 (on-incelemede 290; r2 duzeltmesi icin artirildi).
- `office_control.py`: `_persist(tok, path=None)`, `_private_file`, `--serve` baglantisi, pilot-pencere index'i. Limit 700, PAY 1.
- `test_pairing_store.py`: 11 -> 19 test. Limit 345.

## Self-test (yerel, linux)
test_pairing_store 19/19 · office_pairing 24/24 · office_control 62/62 · test_office_pilot 42/42 · test_pilot_genel 26/26.
Mevcut testler degistirilmedi. Yeni testler kusuru yakaliyor: `--serve` baglantisi, pencere index'i ve `os.link` ayri ayri
geri alindiginda sirasiyla R1, R8 ve R10 FAIL verdi; acik-servis iptal denetimi kaldirildiginda R7 FAIL verdi.

## On-inceleme
`D-244_PRE_REVIEW.md` (deepseek, yuksek 0) uygulamadan ONCE alindi; yanitlari brief'te.

## r1 review duzeltmeleri (`64fc64b`: yuksek 0, orta 2, dusuk 3)
- O-2: acik servis iptali oturum denetiminde gorur ve tum oturumlari aninda dusurur.
- O-1: restart artik iptal araci degil; yerine tek adimli `--revoke-all` gecti. Kalan etki operator notunda beyanli.
- D-1 tek `os.stat` · D-2 uyari "yazilamadi" ile "guvenilir degil"i ayirir · D-3 port yeniden denemesi, baglanti hemen kapanir.

## r2 review duzeltmeleri (`1cb4f1e`: yuksek 0, orta 2, dusuk 2)
- O-2 / N-1: iptal sinyali artik `pairing.revoked` damgasi; anahtarin yazilamadigi ya da guvenilmedigi gecici kipte de
  calisir. Damga yazilamazsa `--revoke-all` basari mesaji vermez, hata ile biter.
- N-2: pencere temizligi zaten `with pairing.lock:` blogunda (`office_control.py` satir 281-285); mutasyon da ayni kilit altinda.
  Iptal denetimi yine de `_live`'dan ayri `_check_revoked` adimina alindi.
- O-1 KABUL (operatore beyanli): restart'ta yasayan oturum bu kararin amacidir; bedeli operator notunda.

## r3 final review (`209bc10`: yuksek 0, orta 1, dusuk 4) — acik kalanlar
- O-1 (orta): yukaridaki operatore beyanli kabul. Reviewer: merge edilebilir.
- N-3: damga yazilamazsa dosyalar silinmis, acik oturumlar yasar durumda kalir; komut hata verir.
- N-4: `revoke_path` verilmeyen `make_server` cagrisinda iptal denetimi kapalidir; uretim yolu verir.
- N-5: iptal algisi dosya zaman damgasi + inode'a dayanir; kaba cozunurluklu dosya sistemlerinde olculmedi.
- N-6: iptalden sonra ayni surecte acilan oturum bir sonraki restart'ta duser.
Dusuk bulgular bu kararda duzeltilmedi (3 tur tavani); sonraki bakim kararina devredildi.

## Operator notu
- Tum oturumlari kapatmak: `python tools/office_pairing.py --revoke-all`. Servis acikken de aninda gecerlidir; sonra
  `OFIS_AC` ile yeniden baglanilir. Yalniz `pairing_sessions.store` dosyasini silmek acik oturumu DUSURMEZ.
- `AGENT_OS_TOKEN_DIR` OneDrive gibi senkron bir klasore yonlendirilmemeli: anahtar kalicidir.
- Davranis degisikligi: calinan oturum artik restart'la kapanmaz; bosta 8 saat, en cok 7 gun yasar.

## Gaps
- Tarayici olcumu linux VM + Chrome ile yapildi (asagida); Windows masaustunde henuz tekrarlanmadi.
- Windows ACL ve `os.link` yolu yerelde olculmedi; CI windows job'u olcer.
- `office_control.py` payi 1 satir (T5): sonraki degisiklikten once sikistirma ya da bolme gerekir.

## Tarayici olcumu (2026-12-23, linux VM, gercek Chrome, 8899 + 8767)
| Surum | Servis durdu | Servis yeniden acildi (sayfaya dokunulmadan) |
|---|---|---|
| D-244 | KONSOL OFFLINE | KONSOL ONLINE, kendiliginden |
| `f5c3425` | KONSOL OFFLINE | OFFLINE kaldi: "Oturum geçersiz. OFIS_AC ile yeniden açın." |

D-244'te servis acikken `--revoke-all`: konsol bir sonraki yoklamada OFFLINE + "Oturum geçersiz".

## TRAP raporu
T1 donmus dosyaya yazilmadi · T4 olculmeyen sayi yok · T5 pay 1, beyanli · T6 verify kaydi yazilmadi; PASS yalniz CI ile.
Commit yalniz karar dalinda; merge, verify kaydi ve denetim yapilmadi.
