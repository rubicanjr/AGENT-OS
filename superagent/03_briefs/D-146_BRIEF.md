# D-146 BRIEF — OWASP Agentic ASI01-ASI10 eslemesi (yalniz dokuman)

## KARAR ID
D-146 · `superagent/03_security_governance/owasp_agentic_asi_mapping.md`: ASI01..ASI10 icin mevcut kontrol / durum / test senaryosu / onerilen karar tablosu. Kod YOK.

## ROL
ARCHITECT + BUILDER: Devin. Is onayi: kullanici mesaji 2026-11-23 00:30 TR (ek, madde 1). Bu brief + allowlist icin onay: kullanici mesajlari 2026-11-23 01:46 ve 08:25 TR ("ARCHITECT isi").
VERIFIER / COMMITTER: kullanici. Bagimsiz review: YAPILMADI (PR #6 `needs-independent-review`).
Durustluk notu: sira TERS. Dokuman `32e2ae1`'de (2026-11-22 21:40 UTC) yazildi; bu brief ve allowlist SONRADAN eklendi (AGENTS.md §3 Faz A sirasi izlenmedi). Brief, yazilmis isi tarif eder; kapsami genisletmez.

## HEDEF
OWASP "Top 10 for Agentic Applications" maddelerini (ASI01..ASI10) AGENT OS'un `master @ a11c484` halindeki kontrollerine eslemek. Her satirda: mevcut kontrol (dosya yolu + satir), durum (Var / Kismi / Bosluk), bir test senaryosu, bosluksa onerilen karar. Kanit: dosyanin kendisi (her kontrol dosya:satir ile). Cikti bir denetim / review / kapanis kaydi DEGILDIR.

## KANIT
- Kullanici talimati (yukarida): yeni dosya, mevcut dosya degismez, adlar birincil yayindan teyit edilir, edilemezse `[T3]`.
- Dis kaynak: OWASP GenAI Security Project duyuru sayfasi (URL ve erisim tarihi dokumanin "Gercek Durum" bolumunde). On kimlik + ad oradan okundu. Tam PDF OKUNAMADI -> dokumanda `[T3]` notu var.
- Ic kaynak: `master @ a11c484` dosya:satir referanslari (dokumanin "Esleme" tablosu). Dis koddan kopya YOK.

## DONDURULMUS
`tools/**`, `scripts/**`, `office3d/**`, `superagent/00_charter/**`, `AGENTS.md`, `office_events.jsonl` ve `superagent/03_security_governance/` altindaki MEVCUT 8 dosya (ozellikle `owasp_llm_top10_mapping.md`). Bu karar yalniz yeni dosya ekler; mevcut dosyalarda 0 satir degisir.

## TRAP LISTESI
T1 donmus=0 satir · T4 olculmeyen sayi yok (durum sayimi tablodan sayildi) · T6 BUILDER verify/commit/denetim YAPMAZ · T10 kanit iceriden (dosya:satir) · T13 yeni bagimlilik yok.
Ek yasaklar (kullanici): mevcut dosya degismez; review / kapanis kaydi yazilmaz; merge yok.

## LIMIT + HEDEF
YOK (yeni belge; satir limiti tanimlanmadi). Olculen: 42 satir, 10158 bayt.

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_security_governance/owasp_agentic_asi_mapping.md` — esleme tablosu. `32e2ae1`'de SHA256 `ed55714a4a59b75d1e2887d8aefe1a2e314e77a5e02bd77061dc88cec00cca00`. Bagimsiz denetim (Claude, 2026-11-23 09:49 TR) sonrasi: 5 satirda `AGENTS.md` satir-numarasi atiflari bolum + sabit ifadeye cevrildi, sinirlar bolumune 1 madde eklendi; kod atiflari DEGISMEDI. Yeni: 43 satir, 10619 bayt, SHA256 `f25b55fad335e2d9f12395022e15cdb2e28bebde471ef3da92cff3429235b12c`.
2. `superagent/03_briefs/D-146_BRIEF.md` — bu dosya.
3. `superagent/03_briefs/D-146_allowlist.json` — GERI ALINDI (kullanici karari 2026-11-23 08:34 TR): yalniz dokuman; karar kapisi allowlist'siz halde docs-only kolundan gecer. `b6aeb50`'de eklenmisti.

## SELF-TEST LISTESI
Calistirilabilir kod yok; self-test YOK. Dokumandaki 10 test senaryosu ONERIDIR ve KOSULMADI (`UNVERIFIED (kosulmadi)`).
Olculenler (PR aciklamasi): `git diff --stat master` = 1 dosya, 42 ekleme (brief + allowlist oncesi); durum sayimi Var 0 · Kismi 8 · Bosluk 2 (ASI07, ASI10).

## CAPABILITY GAPS
- `[CAPABILITY_GAP: owasp_pdf_okunamadi]` — tam belge okunamadi; uzun baslik varyantlari ve resmi azaltim listesi karsilastirmasi yapilmadi (`[T3]`).
- `[CAPABILITY_GAP: test_senaryolari_kosulmadi]` — beklenen sonuclar kod okumasina dayanir.
- `[CAPABILITY_GAP: harness_baglantisi_olculmedi]` — `tools/approvals.py`, `tools/budget.py`, `tools/agent_loop.py` modullerinin ofis kontrol duzlemine bagli olup olmadigi olculmedi.
- Verifier ve allowlist YOK (bilincli; kullanici karari 2026-11-23 08:34 TR): PR #2 `master`'a girdi (`29095fb`); karar kapisi (`scripts/ci_gate.py`) allowlist + verifier olmayan `d-NNN-ad` dalini docs-only sayar ve yalniz dokuman dizinlerinde `*.md` degisikligine izin verir. Bu dalin `master`'a gore farki 2 `*.md` dosyasidir.
  Onceki olcum (`201b3a0` kapisi, yerel benzetim): allowlist JSON'u ILE, verifier yokken `CI_GATE FAIL` (ihlal=1: `D-146_allowlist.json`); allowlist'siz `CI_GATE PASS`. Bu yuzden allowlist geri alindi. Guncel CI sonucu PR #6 aciklamasinda.
- Windows'ta dogrulanmadi (yalniz belge; calisan kod yok).

## REDDEDILENLER
- Mevcut `owasp_llm_top10_mapping.md`'yi guncellemek: talimat disi.
- Bosluklari kapatan kod (ASI07, ASI10): ayri kararlar; bu kararda yalniz oneri.
- `D-146_REPORT.md`, QA self-report, verify kaydi, `DECISION_LOG` satiri: YAZILMADI (kullanici talimati: kapanis kaydini Devin yazmaz).
- Verifier `.ps1` ve allowlist JSON: YOK (docs-only; yukaridaki madde). `DECISION_LOG` satiri: gereksiz (kullanici karari).

## CIKTI
Yollar ve olcumler PR #6 aciklamasinda. Commit (yalniz bu dalda) Devin; merge, verify, denetim: kullanici.
