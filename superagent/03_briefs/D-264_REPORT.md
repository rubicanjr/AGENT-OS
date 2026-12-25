# D-264 RAPOR — düğme kayması, durdurma izi, gönderim metni

## Gerçek Durum (kanıta bağlı)
Kod ve testler yama olarak hazır. Bağımsız inceleme, commit, verify kaydı ve merge YAPILMADI. Ölçümler Linux'ta ve sahte sağlayıcıyla yapıldı; Windows ölçülmedi.
Taban: `490999822a6891c7494b512d8507463b4da7a525`.

## P-1: düğme koordinatları (gerçek Chrome, gerçek Control; piksel, x aralığı)

| Geçiş | Eski | Yeni |
|---|---|---|
| Sonuç geldi | Kabul 943-993, Ret 993-1030 | Aynı |
| İnceleme durumu geldi (1,3-2,5 sn sonra) | **İncelet 943-1092**, Kabul 1092-1142, Ret 1142-1179 | Kabul 943-993, Ret 993-1030, İncelet 1030-1179 |
| İnceleme başladı | Kabul İncelet'in yerine geldi (943-993) | Kabul ve Ret yerinde |
| Kart kendiliğinden durdu | **kapat 1008-1168**, Durdur'un yerine (1102-1159) geldi | Durdur 943-1000 yerinde, kapat 1000-1160 |
| Durdurma bitti, Durdur kayboldu | kapat 943-1103 | kapat 943-1163, Durdur'un yerine (943-1000) geldi: **açık, düşük** |

Ölçüm: her karede görünen düğmelerin yeri kaydedildi; bir düğmenin görülmüş yerine sonradan başka düğme gelirse kayma sayıldı. Yeni sürümde Kabul ve Ret için kayma 0. Durdur ve kapat, Kabul görünürken hiç görünmez (kart durumları ayrı). Düğme satırı metin uzayınca dikey oynar; eski yerine metin gelir, düğme gelmez.
Son satırdaki açık kaymanın sonucu: kapatma iki bilgi ve iki onay ister, tek tıklama kart kapatmaz.

## P-3: yanıt gelmeden ofis kapanıp açılırsa (gerçek Chrome, servis `DELETE` sürerken kapatıldı)

| Sağlayıcı | Yeniden açılışta eski (prova) | Yeni |
|---|---|---|
| `running` | "Görev çalışıyor", iz yok | "Durdurma isteğinin sonucu belirsiz… bittiğini görmeden kapatmayın" |
| `suspended` | "geçmişi bilinmiyor" | Aynı belirsiz metni |
| `exit`, çıktısız | "geçmişi bilinmiyor" | Aynı belirsiz metni |
| `exit`, geçerli çıktı | Kabul/Ret, uyarı yok | "Durdurma istendi… Çıktı yarım olabilir", Kabul/Ret |

Yeniden açılışta kendiliğinden ikinci `DELETE` gitmedi. Eski sütun, prova raporundandır (`7bfe484` + D-254/D-255 yamaları).
Kalıcı kayıt olmadan çözüm yok; yanlış alarm sayımı ve seçenekler brief'te. Günlük şeması değişmedi.

## P-5: ağsız gönderim (gerçek Chrome)

| Durum | Ekran | Sağlayıcıya ulaşan POST |
|---|---|---|
| GitHub ve sağlayıcı kesik | "GEN-AG1 · Gönderilmedi: sağlayıcıya istek gitmedi…"; kart ve claim yok | 0 |
| Ağ döndü, 30 sn | Kendiliğinden gönderim yok; elle yeniden gönderince tek oturum | 1 |
| GitHub açık, sağlayıcı kesik | Kart `submission_uncertain`: "Gönderimin sonucu belirsiz; oturum açılmış olabilir" | 0 |

Hatanın yerine göre kesin/belirsiz tablosu brief'in TASARIM bölümündedir. Yanıtın kaybolması ve 5xx yalnız Node testinde ölçüldü (B1-B5).

## Testler (Linux)

| Ölçüm | Yeni kod | Eski kod |
|---|---|---|
| `test_pilot_iz` | 11/11 | 8'i düşüyor: I1, I3, I4, I5, I6, G1, G2, G3 |
| `office3d_d264_test` | 12/12 | 8'i düşüyor: Q2, Q3, Q5, B1-B5 |
| Bilerek konan 14 hata | 13'ü yakalandı | - |

Yakalanmayan hata İncelet ile Durdur'un yerini değiştirir; ikisi aynı anda görünmediği için davranış aynıdır. Eski kodda düşmeyen I2, G4, G5, Q1, Q4, B6 ve B7 korunması gereken davranışı ölçer.
`scripts/ci_verify.sh`, yama atılacak bir yerel klonda commit edilerek koşuldu: karar kapısı dışındaki bütün denetimler geçti (`test_office_pilot` 42, `genel` 42, `kurtarma` 30, `durdur` 23, `kilit` 15, `tekrar` 11, `inceleme` 16, `durum` 13, `pairing_store` 23, `office_control` 62, CORS, office3d testleri). İlk koşuda `test_office_pilot` R6 düştü: D-205 yanıtına metin eklenmişti. Test değiştirilmedi, kod düzeltildi.
Karar kapısında yalnız iki eksik var: DECISION_LOG satırı ve bağımsız inceleme kaydı. Chrome ölçümleri bu D-205 düzeltmesinden önce alındı; genel (GEN) yol o düzeltmeyle değişmedi.

**Değişen mevcut test:** `test_pilot_durdur.py` R15 ve R21'de `unut` yerine `izsiz` çağrılır. Beklenen değerler aynıdır; bu testler artık izi olmayan durdurmayı ölçer, izli durum `test_pilot_iz.py`'dedir.

**Verifier `tests`:** kapı en az bir regresyon modülü ister; en kısası `office_stream` yazıldı. `test_pilot_iz` aynı işte `ci_regression.txt` ile zaten koşar, ikinci kez eklenmedi.

## İnceleyicinin bakması gereken yer
- `office_pilot_durdur.py` `kayit`: okunamayan iz "var" sayılır. Sonuç fazladan uyarıdır, eksik uyarı değil.
- `iz_birak` başarısızsa durdurma yine gider. O durumda yeniden açılıştan sonra P-3 geri döner; tek belirti servis günlüğündeki `iz_yazilamadi` satırıdır.
- Bitişi görülmüş durdurma da yeniden açılışta "belirsiz" görünür. Durdur'a basmak bitişi okur, ikinci `DELETE` gitmez.

## Ölçülmeyenler (UNVERIFIED)
Windows (iz klasörünün izin ayarı süresi, yazı tipiyle düğme genişlikleri), gerçek sağlayıcı, elektrik kesintisinde izin diske inmesi, eşitleme açıkken davranış.

## Satır / SHA256
| Dosya | Satır/limit | SHA256 |
|---|---|---|
| `tools/office_pilot_durdur.py` | 323/335 | `efc8bafd421f13bf229ab0266cbb455d9336ad9af220bc0b6294cb41ebd9c419` |
| `tools/office_pilot.py` | 862/870 | `eb611bc88304a554f87da37440336af9bf39190831e6ae7fb43c6165e95f96f3` |
| `tools/office_control.py` | 775/785 | `9f2ff64dca3077ba04ed8fc8cc6ffb10f7117bef0700c59b36305ad3e087a9b2` |
| `office3d/office3d_console.js` | 759/770 | `5a78620cea11d269f59972a16beaa86ca224d7c95c95092f6f8421f09ed0fcd4` |
| `tools/test_pilot_iz.py` | 185/240 | `779bb99b6570431b94486878905a5dd689f4e6df2f91372f9faa281e7f56a639` |
| `tools/test_pilot_durdur.py` | 611/630 | `692d88af23ba90a635e26e62e5a5d5aa352a5dc9b6b32e19aa0e8a14d6da17d4` |
| `scripts/office3d_d264_test.mjs` | 80/120 | `738ea9d6a8f17193e26bd2a1118facab6572897ee7b97be622cc92460c4367b0` |
| `scripts/ci_verify.sh` | 86/90 | `65d55efb4d4a1576e21800d363956e4653e1775ace3135fdb2778e9f43b5b86b` |
| `scripts/ci_regression.txt` | 36/38 | `4dfdcd5ac0bf07e1f4edf01404992b22909dfca1a83e1c7aadffdd5f0890840a` |
| `scripts/ci_protected_paths.txt` | 51/54 | `af6d4d10345bd179a9f4c333e12d142aa026a3c63d36c55461b0dfc8d2620b80` |
| `scripts/office_verifier_d264.ps1` | 121/135 | `78b97d063a0d6eb7b88132a2432bea47e4c5cdff503599aeec37c130f2d78077` |
| `superagent/10_operations_runbooks/D-210_PILOT.md` | 150/165 | `cdea07cee16b14d2db71b239053cf50aca73db5393540111cbfcfaf2b1f96e62` |
| `superagent/03_briefs/D-264_BRIEF.md` | 80/130 | `6d15360c6c65dce0c191de136a5f86e0a822d9f110ed8e72454df0d20c23d16a` |
| `superagent/03_briefs/D-264_allowlist.json` | 73/80 | `cebea7e4c089e0eb77a11a2895700dc676c62406ab76403ef81875ed495e9e0d` |
| `superagent/04_docs_memory_context/qa_reports/D-264.json` | 16/32 | `e4fe3945687b471c8811a9efa6d005f168ea24c59fc8d62c20cea7901a04a92e` |

## DECISION_LOG satır önerisi (yamada YOK)
```
| **D-264** | 2026-12-24 · prova bulgulari P-1, P-3, P-5: gec gelen dugme sona eklenir, Kabul ve Ret'in yerine dugme gelmez; durdurma denemesi DELETE'ten once gunluk disinda iz dosyasina yazilir ve yeniden acilista kartta gorunur; ekran "gonderilmedi" sozunu yalniz rezervasyondan onceki hatada soyler, digerinde "gonderildi mi bilinmiyor" · gunluk semasi degismedi · LIMIT SUPERSESSION: office_pilot_durdur 300->335, office_control 775->785, office3d_console 760->770 · gercek Chrome + gercek Control + sahte saglayici (Linux); Windows ve gercek saglayici olculmedi · bagimsiz inceleme: <SONUC> |
```
Satır eklenince `DECISION_LOG.md` 361/370 olur.

## TRAP raporu
T1: allowlist dışı dosya değişmedi. T4: ölçülmeyen sayı yok. T5: en dar paylar `ci_verify.sh` 4, `ci_regression.txt` 2 satır. T6: Linux sonucu PASS sayılmadı, commit ve verify kaydı yok. T9: test gevşetilmedi.

## Açık gap'ler
Brief'teki altı gap geçerlidir.

## Kapanış: bağımsız inceleme (deepseek, `2f49149`: yüksek 0, orta 2, düşük 5)
- O-1 kabul: durdurma kilidi altındaki iz okuması kart başına 0,18 ms sürdü (Linux, 500 okuma); Windows süresi UNVERIFIED. Geçersiz günlük yolu bu okumadan önce de hata verir.
- O-2 kabul: yeni testler `ci_regression.txt` ve `ci_verify.sh` ile koşar; verifier'a eklemek aynı testi iki kez koşturur (D-262).
- D-1 açık: iz dosyaları temizlenmez; durdurulan görev başına bir küçük dosya kalır.
- D-2, D-4 kabul: fazla uyarı yönündedir, durdurmayı ya da kapanışı atlatmaz.
- D-3 beyanlı; D-5 Windows'ta canlı ölçülecek.

## İnceleme sonrası düzeltme (2026-12-25, Devin Review)
- Onaylanan gönderimin HTTP 200 gövdesi okunamazsa ekran uyarı vermiyordu. Artık "Gönderildi mi bilinmiyor" yazar. B8 düzeltmesiz kodda düşer; `office3d_d264_test` 13/13.
