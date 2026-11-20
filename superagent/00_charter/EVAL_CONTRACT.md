# EVAL CONTRACT — D-105 ölçüm hijyeni sözleşmesi

**Durum:** yürürlükte · **Kod:** `tools/eval_contract.py` · **Bağlayıcı tüketici:** `tools/eval_runner.py`
**Kaynak:** orca computer-use bench README (measurement contract, paraphrase). Ölçüm iddiası değil, yöntem alınmıştır.
**Kural:** G-10 append-only; mevcut B1–B32 satırları değişmez, bu sözleşme ek katmandır. stdlib-only.

## 1. Maddeler

1. **Taze fixture:** her deneme taze fixture ile koşar; aynı fixture ikinci denemeye taşınmaz.
2. **Bağımsız oracle:** oracle okuması provider teardown'ından SONRA ve sağlayıcıdan bağımsız yapılır. Bağımsızlık beyan edilir (`oracle_independent`), varsayılan `false` — yani beyan edilene kadar bağımsız sayılmaz.
3. **Hazırlık-geçerlilik muhasebesi:** geçersiz hazırlık (fixture kurulamadı, reset doğrulanamadı) skor paydasından çıkarılır ama koşumu **incomplete** yapar → exit 3. Sessizce yutulmaz.
4. **Görev hatası ≠ altyapı hatası:** geçerli hazırlıkta gözlenen görev hatası benchmark sonucudur (`task_fail`), altyapı hatası değil. Zaman aşımı/bağlantı/kimlik bilgisi hatası `infra_fail`'dir.
5. **Medyan:** yalnız tamamlanan (geçerli hazırlık + `task_fail` veya başarılı) denemelerden hesaplanır. `infra_fail` ve geçersiz hazırlık medyana girmez.
6. **Incomplete → nonzero exit:** geçersiz hazırlık > 0 veya `infra_fail` > 0 ise koşum incomplete'tır, exit 3. Kısmi başarı "ölçüldü" sayılmaz.
7. **Arm rotasyonu:** sıra kayıtlı `rotation_seed`'den deterministik türetilir; aynı seed aynı sırayı verir. Seed raporda saklanır.
8. **Belirsiz mutasyon sonrası retry yok:** mutasyonun uygulanıp uygulanmadığı belirsizse tekrar denenmez (`retry_after_ambiguous_mutation=false`), durum beyan edilir.

## 2. Alan şeması (spec, opsiyonel — hepsi default'lu)

| Alan | Tip | Default | Anlam |
|---|---|---|---|
| `oracle_independent` | bool | `false` | oracle sağlayıcıdan bağımsız mı (beyan) |
| `prep_validity_accounting` | str | `exclude_and_mark_incomplete` | geçersiz hazırlık: payda dışı + incomplete |
| `rotation_seed` | int | `0` | arm sırası rotasyon tohumu (kayıtlı) |
| `observer_span` | str | `whole_trial` | gözlemci kapsamı: tüm deneme |
| `retry_after_ambiguous_mutation` | bool | `false` | belirsiz mutasyon sonrası retry kapalı |

Eski spec'ler bu alanları taşımak zorunda değildir; `validate_spec` default'ları doldurur, tip uyuşmazlığı hata üretir.

## 3. Failure taksonomisi

| Sınıf | Kapsam | Etki |
|---|---|---|
| `task_fail` | assertion/oracle mismatch, doğrulama hatası, yanlış çıktı | benchmark sonucu; medyana girer |
| `infra_fail` | timeout, bağlantı, credential/auth, rate limit, 5xx | ölçüm hatası; koşum incomplete |
| belirsiz | sınıflandırılamayan hata | `infra_fail` sayılır, retry yok |

## 4. Exit kodları

| Kod | Durum | Anlam |
|---|---|---|
| 0 | MEASURED | tüm denemeler tamamlandı, geçersiz hazırlık/infra hatası yok |
| 1 | PARTIAL | koşum yapıldı, ölçüm tamamlanmadı (kapanmayan gap) |
| 2 | NOT_RUN | sözleşme/arg hatası; koşum başlamadı |
| 3 | INCOMPLETE | ölçüm hijyeni ihlali: geçersiz hazırlık veya infra hatası |

## 5. Capability gaps (beyan)

| Gap | Kapsam |
|---|---|
| `[CAPABILITY_GAP: oracle_runtime]` | bağımsız oracle readout yalnız mock; gerçek bağımsız oracle koşumu yok |
| `[CAPABILITY_GAP: prep_reset_nonce]` | nonce-bound reset uygulanmaz; hazırlık geçerliliği beyan düzeyinde |
| `[CAPABILITY_GAP: observer_runtime]` | `observer_span` beyan edilir, gözlemci span koşumu yok |
| `[CAPABILITY_GAP: variance_metric_store]` | medyan/varyans kalıcı deposu yok (B28) |
