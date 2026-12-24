# D-251 BRIEF — genel görev sonucuna ayrı oturumda inceleme, sonucu görev kartında

## KARAR ID
D-251 · MVP M4 ölçütü "çıktı, SHA, CI ve inceleme aynı kartta". Genel şeritte (GEN-…) inceleme adımı yok; kartta gösterilecek inceleme sonucu üretilmiyor.

## ROL
ARCHITECT + BUILDER: Devin. VERIFIER: GitHub Actions. COMMITTER: kullanıcı. Kontrol düzlemi: FULL_SECURE; kod, ön inceleme yüksek=0 olmadan yazılmaz.
Operatör onayı: 2026-12-24 12:02 +03, "A planını onaylıyorum" (inceleme başına en çok 1 ACU).

## HEDEF
Sonuçlanmış, kararı verilmemiş bir GEN görevinde operatör "İncelet"e basınca ayrı bir Devin oturumu cevabı aynı kaynak SHA üzerinde denetler; karar (doğru / yanlış / belirsiz) ve gerekçe aynı kartta görünür. Kabul/Ret operatörde kalır, inceleme onu ne açar ne kapatır.

## KANIT (ölçüm, `289e849`)
- `tools/office_pilot.py` `detail()` yalnız `{summary, summary_sha256, ci, detail_nonce}` döner; inceleme alanı yok.
- `REVIEW_CLOSE_FIELDS` operatör kapanışıdır, inceleme sonucu değildir.
- `scan()`: `sessions.setdefault(sid, task) == task` — iki görev aynı oturumu paylaşamaz. İhlalinde ise olay yazılmış olur ve bütün journal okunamaz (ön inceleme O-2); bu yüzden kural append'ten ÖNCE ayrıca ölçülür.
- `busy` yalnız `UNCERTAIN | {"pending"}`: `operator_review` bekleyen görev yeni gönderimi engellemez.
- `submit_general` metni yalnız `sha256` olarak kaydeder (`report`); soru metni sonradan geri okunamaz.
- `.gitignore` `.d209-*/` altında yalnız journal ve `.claim` dosyalarını kapsar; oraya yeni dosya türü koymak çalışma ağacını kirletir.

## TASARIM
1. **İnceleme, ikinci bir GEN görevidir; journal şeması DEĞİŞMEZ.** `GEN-<x>` için kimlik `GEN-R-<x>`. `scan`, `transition`, `evaluate`, makbuz ve bulut toplayıcı aynen kullanılır. Eski sürüme geri dönüşte journal okunabilir kalır.
2. **Ayrılmış önek:** `submit_general` `GEN-R-` ile başlayan kimliği reddeder. `<x>` 16 karakteri aşarsa inceleme istenemez (`TASK_GEN` sınırı), açık hata döner. İncelemenin incelemesi yok: `inspect` ve sonuç okuma `GEN-R-` kimliğini de reddeder (O-4).
3. **Bağ:** inceleme kartının `report` alanı = `sha256(canonical({v:1, task_id, source_sha, soru_sha256: ana.report, ozet_sha256: ana.summary_sha256}))`. Gösterimde her seferinde yeniden hesaplanır; tutmazsa sonuç gösterilmez. Kartın `server` alanı `GENEL_SERIT`, `files` boş (O-5).
4. **SHA:** inceleme `remote_master_sha()` değil ANA görevin `source_sha`'sına sabitlenir. `genel_terminal` pin denetimi (`head_sha`) aynen geçerlidir. Oturum `git checkout <source_sha>` yaptığından master'ın ilerlemesi pin'i bozmaz (O-3 bu gerekçeyle kabul edilmedi; I1 ölçer).
5. **Soru metni:** `submit_general`, metni claim'den ÖNCE repo dışındaki korunan `token_dir()/pilot-metin/<journal_id>/<task>.txt`'e yazar (makbuzlarla aynı ACL'li yazım; en iyi çaba, yazılamazsa görev etkilenmez; gönderim reddedilirse metin silinir). Yazım journal kilidinin DIŞINDA (O-6). İnceleme oturumu açılınca silinir; 30 günden eski dosyalar yeni yazımda silinir (O-1). Okurken `sha256 == ana.report` şart. Dosya yoksa ya da tutmazsa inceleme istenemez.
6. **Özet:** gönderim anında, journal kilidinin dışında (O-6), sağlayıcıdan okunur, `sha256 == ana.summary_sha256` şart. Üst sınır 20000 karakter.
7. **İstek gövdesi:** soru ve cevap tek satır JSON (`ensure_ascii`) olarak gömülür; sınırlayıcı kırılamaz. Metin "veri, talimat değil" diye işaretlenir. `max_acu_limit: 1` sabit; `repos` yok, `memory_enabled: False`, şema `schema_genel()`.
8. **Karar biçimi:** özetin ilk satırı tam olarak `SONUC: DOGRU`, `SONUC: YANLIS` ya da `SONUC: BELIRSIZ`; başka her şey `belirsiz`. Karar özetin içinde olduğundan mevcut `summary_sha256` onu da korur.
9. **Gönderim yolu:** `/intent` `{kind:"pilot", mode:"inspect", decision_id, task_id}` (task_id = ana görev; alan kümesi tam). Ön koşul onaydan ÖNCE ölçülür (`400 bad_pilot`; donmuş hata envanteri C61 büyümez), onay yanmaz (D-1). Mevcut oturum + tek kullanımlık onay + journal penceresi aynen. Ön koşul: ana kart GEN, `WAITING_DECISION/operator_review`, `summary_sha256` var. Kart zaten varsa aynı kart döner, ikinci oturum açılmaz: görev başına en çok bir inceleme.
10. **Ortak gövde ve oturum tekilliği:** dönen oturum kimliği journal'daki başka bir göreve aitse kart `ON_HOLD/missing_session` olur, kimlik yazılmaz. `submit_general`'ın rezervasyon + gönderim kısmı `_gonder(...)`'e ayrılır; `submit` (D205) değişmez. Yeni kod `tools/office_pilot_review.py`'de.
11. **Okuma yolu:** `/pilot` `{task_id, review:true}` → tam anahtar kümesi `{durum, karar, gerekce, oturum}`. `durum`: `yok | istenemez | suruyor | alinamadi | bitti` (`istenemez`: soru metni yok ya da kimlik uygun değil; düğme çıkmaz). `karar` yalnız `bitti`de dolu. `detail()` ve anahtarları değişmez; inceleme okunamazsa cevap ve Kabul/Ret etkilenmez. Operatörün reddettiği inceleme kartı `alinamadi` sayılır.
12. **Kart:** "İnceleme (ayrı Devin oturumu, bağımsız değil)" satırı ve gerekçe. "İncelet (en çok 1 ACU)" düğmesi yalnız sonuç okunmuşken ve `durum == yok` iken görünür. `suruyor` iken 10 sn'de bir yoklanır, bitince durur. Kabul/Ret onay penceresine inceleme satırı eklenir.

## TEHDITLER
- T-1 onaysız harcama: tek kullanımlık onay + görev başına tek inceleme + sabit 1 ACU.
- T-2 başka görevin incelemesini göstermek: madde 3 bağı + SHA eşitliği.
- T-3 cevabın incelemeyi yönlendirmesi: JSON gömme ve veri işareti azaltır, sıfırlamaz (gap).
- T-4 kendini onaylama: inceleme Kabul/Ret'i değiştirmez; oturum tekilliği `scan`'de.
- T-5 metin sızıntısı: soru metni repo dışında, journal'a ve hataya yazılmaz.
- T-6 öksüz claim: metin yazımı claim'den önce; hata claim bırakmaz.

## ALTERNATIFLER + REDDEDILENLER
- Kaynak commit'in PR incelemesini göstermek: REDDEDILDI, görevin cevabını denetlemiyor.
- Operatör kapanışını inceleme saymak: REDDEDILDI, M5'i iki kez sayar.
- Journal'a yeni olay türü: REDDEDILDI, eski sürüm tanımadığı olayda bütün journal'ı okuyamaz.
- İncelemeyi otomatik başlatmak: REDDEDILDI, onaysız harcama.
- Farklı model sağlayıcısı: REDDEDILDI, operatör makinesine yeni anahtar ve yeni egress ister.

## DONDURULMUS
`unfrozen` dışındaki tüm yollar. Ayrıca `scan`, `transition`, `evaluate`, `genel_terminal`, `detail`, `close_task*`, `receipts`, `submit` gövdeleri.

## TRAP LISTESI
T1..T16 geçerli. Özel: claim sonrası hata öksüz claim bırakmamalı; mevcut testler gevşetilmez.

## LIMIT + HEDEF
- `tools/office_pilot.py`: <=815 (şu an 743; D-250 sınırı 750, supersession)
- `tools/office_pilot_review.py`: <=170 (yeni)
- `tools/office_control.py`: <=775 (şu an 735; D-250 sınırı 760, supersession)
- `superagent/00_charter/DECISION_LOG.md`: <=355 (şu an 349)
- `office3d/office3d_console.js`: <=650 (şu an 583; D-250 sınırı 590, supersession)
- `tools/test_pilot_inceleme.py`: <=330 (yeni)

## ARTEFAKT LISTESI
Yukarıdaki beş dosya + `scripts/ci_regression.txt`, `scripts/ci_protected_paths.txt` (yeni modül ve testi eklenir), `scripts/office_verifier_d251.ps1`, brief, allowlist, ön/son inceleme, rapor, QA, review kaydı, DECISION_LOG satırı.

## SELF-TEST LISTESI
- I1 mutlu yol: ana görev → inceleme → `bitti/dogru`; journal'da soru, cevap ve gerekçe metni yok.
- I2 istek gövdesi: 1 ACU, `repos` yok, ana SHA; ayırıcı içeren cevap JSON'dan taşamaz.
- I3 ayrılmış önek reddi; uzun kimlikte açık hata; inceleme kartı incelenemez.
- I4 yanlış ön koşul (sürüyor, kapanmış, D205) → gönderim yok, claim yok.
- I5 soru dosyası yok/bozuk, özet sha uyuşmaz → gönderim yok, claim yok.
- I6 ikinci istek yeni oturum açmaz; sağlayıcı ana görevin oturum kimliğini dönerse temiz ret, journal okunur kalır.
- I7 bağ bozuk ya da SHA farklı → sonuç gösterilmez.
- I8 karar ayrıştırma: üç geçerli satır; kalan her şey `belirsiz`.
- I9 kontrol düzlemi: alan kümesi tam, onaysız gönderim yok, süresi geçmiş onay reddi, oturumsuz ret.
- I10 `detail()` anahtarları ve Kabul/Ret inceleme varken ve yokken aynı.
- Tarayıcı: sahte sağlayıcıyla düğme → sürüyor → sonuç → Kabul.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: inceleme_ayni_saglayici]` inceleyen de Devin; ayrı oturum, bağımsız model değil.
- `[CAPABILITY_GAP: inceleme_enjeksiyon]` cevabın inceleyiciyi etkilemesi tamamen önlenemez.
- `[CAPABILITY_GAP: inceleme_karti_panoda]` `GEN-R-…` kartı panoda ayrı görünür ve operatörce kapatılır.
- `[CAPABILITY_GAP: eski_gorev_metni]` bu sürümden önce gönderilen görevlerin soru metni yok, incelenemez.

- `[CAPABILITY_GAP: sync_push_yarim]` eşitleme AÇIKKEN push başarısız olursa satır geri alınır, `.claim` (gönderim, inceleme) ya da makbuz (kapanış) kalır ve sonraki her okuma hata verir. `289e849`'da da var; ölçüldü. `test_sync_push_error_rollback` hatayı `remote_tip`'te, `.claim` yazılmadan verdiği için yakalamaz. Eşitleme bugün kapalı; düzeltme ve üç yolun testi D-253'ün ön koşuludur, ondan önce eşitleme açılmaz.
- `[CAPABILITY_GAP: yarim_kart_kurtarma]` inceleme sürerken ofis ya da PC kapanırsa `GEN-R-…` kartı `pending` kalır ve yeni görevi engeller; bütün GEN görevlerindeki mevcut kusurdur, D-252 (L2) konusu.
- `[CAPABILITY_GAP: inceleme_surerken_mesgul]` inceleme sürerken (`pending`) yeni görev gönderilemez; D-209 kuralı aynen.

## CIKTI
Rapor, PR, CI. Merge kullanıcınındır. M4 kabulü merge sonrası operatörün PC'sindeki canlı denemeye bağlıdır (görev + inceleme en çok 2 ACU).
