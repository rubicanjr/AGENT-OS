# D-275 — Fleet: çıktı özeti denetimi ve deneme sınırı

## Gerçek Durum (kanıta bağlı)
Taban `bcefc0e` (`d-269-ad-deger`). **[ÖLÇÜLDÜ]** = Linux, sentetik veri. Windows: UNVERIFIED. Satır numaraları tabandandır.

## KARAR ID
D-275 · `accept`, teslim edilen dosyalarla uyuşmayan `output_rev` değerini reddeder; aynı görev en çok 3 kez atanır.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: operatör. Bağımsız inceleme YAPILMADI. Operatör onayı bekliyor.

## HEDEF
Kabul kaydındaki özet, gerçekten sınanan baytlara ait olsun. Başarısız iş sonsuza kadar yeniden atanmasın.

## KANIT: sözleşmede kim neyi doğruluyor

| Alan | Kim verir | Tabanda ne yapılır |
|---|---|---|
| `verifier`, `base_rev`, `test_id`, `test_sha`, yollar | Çağıran | Atamadaki değerle karşılaştırılır (`fleet.py:204`-`:218`) |
| `dosyalar` (yol + içerik) | Çağıran | `test_fn` bu içerik üzerinde yeniden koşar (`:221`-`:227`) |
| `test_fn` | Çağıran | Eski içerikte kırmızı, teslimde yeşil olmalı |
| `output_rev` | Çağıran | **Yalnız boş mu diye bakılır** (`:208`), sonra kabul kaydına yazılır (`:229`) |

**Tasarım mı, hata mı?**
- `output_rev` D-197'de serbest bir revizyon adıydı; testler `"R-9"` kullanıyordu. Bu bölüm tasarımdı.
- D-197 brief'i ayrıca kabulün "izinli değişikliğin yolu ve özeti" ile bağlanmasını ister; R4 "eski çıktı" için ret ister. Özet bağı koda hiç girmemiş. **Eksik olan budur, hata sayılır.**
- Denetim doğrulayıcıda da yapılmıyor: `test_fn` yalnız dosyaları alır, `output_rev` değerini görmez. Doğrulayıcı onu denetleyemez.
- Bu yüzden denetim, içeriği ve özeti birlikte gören tek yerde, `accept` içinde olmalı.

**Deneme sınırı:** `dispatch`, `failed` durumunu koşulsuz `ready` yapar. D-197 yeniden atamayı bilerek açtı, sınır koymadı. 10 istekte 10 deneme verildi [ÖLÇÜLDÜ].

**Etki:** `accept` ve `dispatch` çağıran tek ürün kodu `fleet_demo`'dur (`agent_runner --fleet-demo`). Gerçek işçi bağlı değil; bugün canlı bir akış etkilenmez.

## TASARIM
1. **`output_digest(dosyalar)`:** Her yolun içeriğinin SHA256'sı alınır, yol sırasına göre JSON yazılır, onun SHA256'sı döner. İçerik `str` ya da `bytes` değilse `None`.
2. **`accept`:** `output_rev` bu özetle birebir aynı değilse `output_rev_mismatch`. Denetim `test_fn`'den önce, diğer bağ denetimlerinden sonradır. Ret iz bırakmaz; aynı deneme doğru özetle yeniden sunulabilir.
3. **`MAX_ATTEMPTS = 3`:** 1 ilk + 2 onarım. Kaynak: `00_charter/CANONICAL_SOURCES/MASTER_FABRIKA.MD.txt:919`. Kaynak model onarım döngüsünü anlatır; göreve uygulamak benim yorumumdur.
4. **`dispatch`:** Üçüncü deneme de başarısızsa görev `failed` kalır, `ValueError` "deneme_siniri:3/3" yazar. `explain` deneme sayısını gösterir. Bağlı görevler açılmaz.

## DAVRANIŞ DEĞİŞİKLİĞİ (beyan)
- `output_rev` artık serbest ad olamaz: `"R-9"` ya da git SHA'sı reddedilir. Çağıran `fleet.output_digest` kullanır.
- 4. atama istisna verir. Devam için operatör yeni görev açar; sıfırlama yolu bilerek yok.
- Var olan testlerde üç `output_rev` girdisi özetle değişti; koşulların hiçbiri değişmedi. F25, eski dokuz bozumun hâlâ kendi nedeniyle reddedildiğini sabitler.

## DONDURULMUS
Allowlist `unfrozen` dışındaki her yol; özellikle `tools/agent_runner.py`, `superagent/00_charter/FLEET_CONTRACT.md`.

## TRAP LISTESI
T1–T16 (`TRAP_LIST.md`) geçerli. T6: verify kaydı yazılmadı. T9: test koşulu gevşemedi.

## LIMIT + HEDEF
`D-275_allowlist.json` içindedir. LIMIT SUPERSESSION: `tools/fleet.py` 520 -> 560, `DECISION_LOG.md` 372 -> 376.

## ARTEFAKT LISTESI
1. `tools/fleet.py` — düzeltme ve F25–F30.
2. `scripts/ci_regression.txt` — `fleet` 25 -> 31; satır sayısı 40, değişmedi.
3. `scripts/office_verifier_d275.ps1` — D-139 şablonu.
4. `superagent/03_briefs/D-275_BRIEF.md`.
5. `superagent/03_briefs/D-275_allowlist.json`.
6. `superagent/03_briefs/D-275_REPORT.md`.
7. `superagent/04_docs_memory_context/qa_reports/D-275.json`.

## SELF-TEST LISTESI
| Test | Beklenen |
|---|---|
| F25 | Dokuz bozumun her biri kendi nedeniyle reddedilir |
| F26 | Yanlış özet reddedilir; kabul izi yok, test koşmaz, bağlı görev açılmaz |
| F27 | Aynı denemede doğru özet sonra kabul edilir |
| F28 | Özet sıradan bağımsız, yola ve içeriğe bağlı |
| F29 | 4. deneme açık nedenle reddedilir, iz bırakmaz; başka görev ilerler |
| F30 | 3. deneme kabul edilebilir |

## CAPABILITY GAPS
- [CAPABILITY_GAP: kotu_niyetli_dogrulayici] Çağıran sahte içerik ve ona uyan özeti birlikte verirse denetim geçer. Özet yanlış ya da eski eşleşmeyi yakalar, kaynağın doğruluğunu kanıtlamaz.
- [CAPABILITY_GAP: accept_tekrari] Aynı denemede reddedilen `accept` sayısı sınırsızdır (10/10 ret ölçüldü). Saymak, yetkisiz bir çağrının deneme hakkını tüketmesine yol açardı.
- [CAPABILITY_GAP: yeni_gorevle_asma] Aynı iş yeni görev olarak açılırsa sayaç sıfırdan başlar.
- [CAPABILITY_GAP: sozlesme_belgesi] `FLEET_CONTRACT.md` `accept` ve deneme sınırını anlatmıyor; korunan yol olduğu için dokunulmadı.

## REDDEDILENLER
- Yalnız 64 haneli değerleri denetlemek: `"R-9"` yazan çağıran denetimi atlardı.
- Denetimi `test_fn`'e bırakmak: her çağıranın ayrıca yazması gerekir, unutan açık kalır.
- Sınırda `{"ok": False}` döndürmek: dönüşü okumayan çağıran işin atandığını sanabilir.

## CIKTI
Yama ve rapor. Commit, push, PR, verify kaydı ve denetim YAPILMADI.
