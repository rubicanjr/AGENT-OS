# D-268 — JWT maskeleme ve iç içe değer

## Gerçek Durum (kanıta bağlı)
Taban `7414668` (`d-266-iz-maskeleme`). **[ÖLÇÜLDÜ]** = Linux, uydurma değer. Windows ve gerçek sağlayıcı: UNVERIFIED.

## KARAR ID
D-268 · JWT (`eyJ...`) kalıbı `tools/redaction.py` içinde; `{"token": {"v": "..."}}` yapısında değer kapanır.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. FULL_SECURE: bağımsız inceleme YAPILMADI.

## HEDEF
`mask_strict`, `has_secret` ve `mask_secrets` JWT'yi aynı kalıpla tanısın; SHA, kimlik, yol, düz base64 ve sayaç alanları aynen kalsın.

## KANIT
- Tabanda `has_secret(<JWT>)` `False` döner [ÖLÇÜLDÜ]. Yalnız önünde `Bearer ` varsa ya da gizli adlı bir alandaysa kapanıyordu.
- `has_secret` = `mask_strict` değiştirdi mi; `mask_secrets` önce `mask_strict` çağırır. Kalıp `_TOKEN`'a eklenince üçü de onu kullanır.
- `mask_value` iç sözlüğe inerken üst alan adını unutuyordu; `{"token": {"v": ...}}` açık kalıyordu [ÖLÇÜLDÜ].

## TASARIM
1. **`_JWT`:** `eyJ` ile başlayan başlık + nokta + içerik. Üç biçim: imzalı ya da imzasız JWT, beş parçalı JWE, `eyJ...` ile başlayan imzalı oturum çerezi. Önünde harf, `_`, `%3D` olsa da yakalanır.
2. **Nokta şarttır:** noktasız `eyJ...` düz base64 JSON'dur, maskelenmez.
3. **Süre:** `(?!eyJ)` yinelenen `eyJ` dizisinde her başlangıcın sonuna kadar taramasını engeller; süre doğrusal kalır.
4. **`_TASIYICI`:** gizli adlı alanın altındaki `v`, `val`, `value`, `raw`, `plain`, `plaintext` üst adı devralır. Diğer alt alanlar (`type`, `id`, `count`, `sha`) aynen kalır; sayı hiç değişmez.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/office_control.py` (D-267), `tools/tracing.py`, `tools/approvals.py`, `tools/agent_loop.py`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: mevcut test değişmedi, yalnız yenisi eklendi.

## LIMIT + HEDEF
`D-268_allowlist.json` içindedir. LIMIT SUPERSESSION: `tools/redaction.py` 225 -> 270.

## ARTEFAKT LISTESI
1. `tools/redaction.py` — `_JWT`, `_TASIYICI`, J1–J3, V4, B3.
2. `scripts/ci_regression.txt` — `redaction` 40 -> 45.
3. `scripts/office_verifier_d268.ps1` — D-139 şablonu.
4. `superagent/03_briefs/D-268_BRIEF.md`.
5. `superagent/03_briefs/D-268_allowlist.json`.
6. `superagent/03_briefs/D-268_REPORT.md`.
7. `superagent/04_docs_memory_context/qa_reports/D-268.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| J1 | Altı belirteç biçimi, yedi ön ek ve beş son ekle üç işlevde de kapanır |
| J2 | Başlık da kapanır; `Bearer` ve JSON içinde bozulma yok |
| J3 | Noktasız base64, SHA, GEN kimliği, yol aynen |
| V4 | İç içe değer kapanır; sayaç, tip, kimlik aynen |
| B3 | 300 KB zorlayıcı girdiler 15 saniyenin altında |

## CAPABILITY GAPS
- [CAPABILITY_GAP: kisa_deger] 4 karakterden kısa değer (`{"token": "abc"}`) maskelenmez.
- [CAPABILITY_GAP: ic_ice_diger_alan] Taşıyıcı listesi dışındaki alt alanda (`{"token": {"data": "..."}}`) değer açık kalır.
- [CAPABILITY_GAP: ic_ice_duz_metin] `mask_secrets` düz metindeki `{"token": {"v": "..."}}` için alan adına bakmaz; bellek yazımı ve sağlayıcı isteği bu yoldadır.
- [CAPABILITY_GAP: jwt_bicimi] `eyJ` ile başlamayan başlık (boşluklu JSON: `eyAi`, `ewog`), satıra bölünmüş ya da noktası kodlanmış (`%2E`) JWT yakalanmaz.
- [CAPABILITY_GAP: noktali_rastgele] Noktayla ayrılmış rastgele base64url metinde `eyJ` denk gelirse maskelenir (300.000 üçlüde 26).

## REDDEDILENLER
- Bütün alt alanların üst adı devralması: `type`, `id`, `count`, `sha`, `token_count` maskelendi [ÖLÇÜLDÜ].
- Noktasız `eyJ...` maskelemek: düz base64 JSON'u bozar.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
