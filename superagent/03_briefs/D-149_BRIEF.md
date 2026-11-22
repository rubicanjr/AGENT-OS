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
Repo DISI: gizli 9 gorevin metni (kullaniciya oturumda ek olarak iletilir).

## SELF-TEST LISTESI
Calistirilabilir kod yok; self-test YOK. Yapisal denetim (tek seferlik betik, repoda degil): sayim 21 + 9 = 30, sinif basina 5, rubrik anahtarlari, manifest SHA256 eslesmesi, gizli baslik sizintisi yok -> hepsi gecti (PR aciklamasi).

## CAPABILITY GAPS
`[CAPABILITY_GAP: kosucu_yok]` · `[CAPABILITY_GAP: denetleyici_kodu_yok]` · `[CAPABILITY_GAP: girdi_fixture_yok]` (ayrinti: `superagent/05_skills/eval/README.md`).

## REDDEDILENLER
- Kosucu / mock saglayici / gercek kosum: kapsam disi (talimat: tasarim ve veri).
- `D-149_REPORT.md`, QA self-report, verify kaydi, `DECISION_LOG` satiri: YAZILMADI. Kullanici talimati: "kendi review veya kapanis kaydini yazma"; kanit PR aciklamasinda.
- Verifier `.ps1` taslagi: YAZILMADI (olculecek kod / limit yok). Gerekli gorulurse kullanici karari.

## CIKTI
Yollar ve olcumler PR aciklamasinda. Commit (yalniz bu dalda) Devin; merge, verify, denetim: kullanici.
