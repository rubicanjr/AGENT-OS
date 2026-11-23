# D-149 BRIEF — degerlendirme gorev seti (tasarim + veri)

## KARAR ID
D-149 · `superagent/05_skills/eval/` altinda 30 gorevlik set, karar sablonu, olcum plani. Kosum YOK.

## ROL
ARCHITECT + BUILDER: Devin. Onay: kullanici mesaji 2026-11-23 00:30 TR (gece emri eki, madde 3). VERIFIER / COMMITTER: kullanici. Bagimsiz review: YAPILMADI (PR `needs-independent-review`).

## HEDEF
Modelleri / skill'leri AGENT OS'a ozgu gorevlerde karsilastirmak icin olculebilir bir gorev seti TASARLAMAK: 30 gorev (girdi, olcutler, 5/3/0 rubrigi), %30'u gizli, bir karar sablonu ve bir olcum plani. Kanit: yapisal sayim denetimi. Model kosumu bu kararin kapsaminda degildir.

## KANIT
Kullanici talimati (yukarida). Gorevlerin dayandigi repo gercekleri `master @ a11c484`'te dogrulandi (`README.md` "Sayim" altindaki not). Dis referans / kod kopyasi YOK.

## DONDURULMUS
`tools/**`, `scripts/**`, `office3d/**`, `superagent/05_skills/` altindaki MEVCUT dosyalar, `superagent/07_eval/**`, `superagent/00_charter/**`, `AGENTS.md`, `office_events.jsonl`. Bu karar yalniz yeni dosya ekler.

## TRAP LISTESI
T1 donmus=0 satir · T2 rubrik yalniz 5/3/0 · T4 olculmeyen sayi yok (plandaki araliklar hesaplandi, olcum degil) · T6 BUILDER verify/commit/denetim YAPMAZ · T10 kanit iceriden · T13 yeni bagimlilik yok.
Ek yasaklar (kullanici): canli LLM cagrisi yok; modeller arasi esdegerlik iddiasi yok.

## LIMIT + HEDEF
YOK (yeni belge / veri dosyalari; satir limiti tanimlanmadi).

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/05_skills/eval/README.md` — sema, rubrik, sayim, eksikler.
2. `superagent/05_skills/eval/tasks_public.json` — 21 acik gorev.
3. `superagent/05_skills/eval/hidden_manifest.json` — 9 gizli gorevin kimlik + SHA256 ozeti.
4. `superagent/05_skills/eval/DECISION_TEMPLATE.md` — karar sablonu.
5. `superagent/05_skills/eval/MEASUREMENT_PLAN.md` — olcum plani.
6. `superagent/03_briefs/D-149_BRIEF.md`, 7. `superagent/03_briefs/D-149_allowlist.json`.
8. `scripts/office_verifier_d149.ps1` — `office_verifier_d139.ps1`'in `D-139` -> `D-149` bayt-esit kopyasi (kullanici karari 2026-11-23 08:34 TR, madde 4; `master @ 29095fb`).
Repo DISI: gizli 9 gorevin metni (kullaniciya oturumda ek olarak iletilir).

## SELF-TEST LISTESI
Calistirilabilir kod yok; self-test YOK. Yapisal denetim (tek seferlik betik, repoda degil): sayim 21 + 9 = 30, sinif basina 5, rubrik anahtarlari, manifest SHA256 eslesmesi, gizli baslik sizintisi yok -> hepsi gecti (PR aciklamasi).

## CAPABILITY GAPS
`[CAPABILITY_GAP: kosucu_yok]` · `[CAPABILITY_GAP: denetleyici_kodu_yok]` · `[CAPABILITY_GAP: girdi_fixture_yok]` (ayrinti: `superagent/05_skills/eval/README.md`).

## REDDEDILENLER
- Kosucu / mock saglayici / gercek kosum: kapsam disi (talimat: tasarim ve veri).
- `D-149_REPORT.md`, QA self-report, verify kaydi, `DECISION_LOG` satiri: YAZILMADI. Kullanici talimati: "kendi review veya kapanis kaydini yazma"; kanit PR aciklamasinda.
- Verifier: EKLENDI (artefakt 8). `superagent/05_skills/**` korunan yoldur (`scripts/ci_protected_paths.txt`); karar kapisi allowlist + verifier ister. Allowlist `tests` = `skill_lint`, `journal_sha_unchanged` (verifier yalniz `tools/` modul adlarini kosar; yapisal sayim icin repoda kosucu yok).
- Bagimsiz review kaydi (`D-149-review.json`) ve `DECISION_LOG` D-149 satiri: YAZILMADI (Devin yazmaz). Karar kapisi bu ikisi olmadan YESIL OLMAZ; guncel CI sonucu PR aciklamasinda.
- `hidden_manifest.json`: bu commit'te DEGISMEDI (kullanici karari: Claude'un gizli setiyle degistirilecek).
- (2026-11-23 09:49 TR, kullanici talimati) `hidden_manifest.json` Claude'un `PE-HIDDEN-001` setinin manifestiyle BIREBIR degistirildi (surum 0.2.0, 12 gorev H01-H12, sahip `claude`); `README.md`'ye "Puanlama `a11c484` anlik goruntusuyle yapilir." satiri eklendi. BUILDER set icerigini GORMEDI. (2026-11-23 10:00 TR, kullanici karari) `README.md` ve `MEASUREMENT_PLAN.md` 21 acik + 12 gizli = 33 gorev, gizli orani %36'ya gore guncellendi (Wilson araliklari yeniden hesaplandi: 17/33, 26/33, 6/12). `[CAPABILITY_GAP: kalan_belgeler_9_gizli_sayiyor]` `DECISION_TEMPLATE.md` ("gizli (9)"), `tasks_public.json` aciklamasi ve bu brief'in ust bolumleri hala 9 gizli / 30 gorev yazar (talimat disi, DEGISTIRILMEDI). `[CAPABILITY_GAP: kimlik_cakismasi_H01_H03]` acik gorevler H01-H03 ile manifestteki H01-H03 ayni kimligi tasir (Devin Review bulgusu, dogrulandi); karar kullanicida.
- (2026-11-23 10:30 TR, kullanici karari) `PE-HIDDEN-001` GECERSIZ: set icerigi D-153 eki olarak yanlislikla BUILDER'a (Devin) iletildi, Devin dosyayi okudu ve bildirdi; VM'deki kopya silindi (2026-11-23T07:31:09Z). `hidden_manifest.json` `PE-HIDDEN-002` manifestiyle BIREBIR degistirildi (surum 0.3.0, 12 gorev `G2-01`-`G2-12`). BUILDER `PE-HIDDEN-002` icerigini GORMEDI. Anahtar `(set_id, id)`: `README.md` "Gizli gorevler". Acik `H01`-`H03` ile kimlik cakismasi yeni kimliklerle KALKTI (olculdu: kesisim bos). `[CAPABILITY_GAP: eval_kosucu]` kosucu yok; anahtar kurali yalniz dokumandir.

## CIKTI
Yollar ve olcumler PR aciklamasinda. Commit (yalniz bu dalda) Devin; merge, verify, denetim: kullanici.
