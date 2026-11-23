# D-150 BRIEF — AGENTS.md §2.10 "yeni kod yazmadan once sor" kurali (docs, tek satir)

## KARAR ID
D-150 · `AGENTS.md` §2'ye madde 10: yeni kod yazmadan once dort soru (gerekli mi / repoda var mi / stdlib-vanilla JS / platform ozelligi). Kod YOK.
ID notu: ARCHITECT secimi. Bilinen en yuksek numaradan (D-149) sonraki; D-147 (DURABLE_EXEC) ve D-148 (TELEMETRY) baska konulara planli. Kullanici baska numara verirse dosya adlari degisir.

## ROL
ARCHITECT + BUILDER: Devin. Is onayi: kullanici mesaji 2026-11-23 00:30 TR (ek, madde 4). Bu brief + allowlist icin onay: kullanici mesajlari 2026-11-23 01:46 ve 08:25 TR ("ARCHITECT isi").
VERIFIER / COMMITTER: kullanici. Bagimsiz review: YAPILMADI (PR #9 `needs-independent-review`).
Durustluk notu: sira TERS. Satir `d8cfbac`'te (2026-11-22) yazildi; bu brief ve allowlist SONRADAN eklendi. Dal adi `docs-agents-precode-rule` karar ID'si tasimiyor (PR acilirken ID yoktu).

## HEDEF
Tum ajanlarin okudugu sozlesmeye, gereksiz kod yazimini onleyen bir karar sirasi eklemek. Metin kullanicinin verdigi cumledir, BIREBIR alindi. Kanit: `git diff master -- AGENTS.md` = 1 dosya, 1 ekleme, 0 silme.

## KANIT
- Kullanici talimati (yukarida), kural metni birebir.
- Olcum (`d8cfbac`): `AGENTS.md` 128 -> 129 satir, 11423 -> 11684 bayt (+261); SHA256 `8acde7eccbec5e712232690bec0dc5463f68986ef9ce2c2d01f855d6462743c3`. Sinir 16384 bayt (PR #2'nin CI'i olcer; Devin'in kural yukleyicisi dosyayi 16384 baytta keser).
- Dis referans / kod kopyasi YOK.

## DONDURULMUS
`AGENTS.md`'nin §2 madde 10 DISINDAKI her satiri; `tools/**`, `scripts/**`, `office3d/**`, `superagent/00_charter/**`, `office_events.jsonl`.

## TRAP LISTESI
T1 donmus=0 satir (AGENTS.md'de yalniz 1 ekleme) · T4 olculmeyen sayi yok · T5 limit payi (asagida) · T6 BUILDER verify/commit/denetim YAPMAZ · T10 kanit iceriden.
Ek yasaklar (kullanici): merge yok; review / kapanis kaydi yazilmaz; PR #2 merge edilene kadar `AGENTS.md` satirina dokunulmaz (01:46).

## LIMIT + HEDEF
`AGENTS.md` < 16384 bayt (sert sinir). Bu dalda olculen 11684 (pay 4700).
Kullanici karari (01:46): PR #2 merge edildikten sonra bu PR `master`'a gore yeniden duzenlenir; birlesik dosya <= 15500 bayt. Olculen birlesim (PR #2 `201b3a0` + bu dal, yerel benzetim): 16639 bayt -> hedef icin en az 1139 bayt kisaltma gerekir; kural metni gerekirse kisaltilir. Durum: `PARKED_DEPENDS_ON: #2`.

## ARTEFAKT LISTESI (tek tek sayili)
1. `AGENTS.md` — §2'ye madde 10 (1 satir).
2. `superagent/03_briefs/D-150_BRIEF.md` — bu dosya.
3. `superagent/03_briefs/D-150_allowlist.json`.

## SELF-TEST LISTESI
Calistirilabilir kod yok; self-test YOK. Olculenler: bayt sayisi (yukarida), `git diff --numstat master -- AGENTS.md` = `1 0`.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: birlesik_boyut_asimi]` — PR #2 ile birlikte 16639 bayt (> 16384). Yukaridaki LIMIT bolumu.
- `[CAPABILITY_GAP: dal_adi_karar_id_tasimiyor]` — PR #2'nin kapisi (`scripts/ci_gate.py` @ `201b3a0`) karar numarasini dal adindan (`d-NNN-ad`) okur. Olculen (yerel benzetim, taban = PR #2 dali): bu dal `CI_GATE FAIL` ("karar/allowlist olmadan degisen ... yol: AGENTS.md" + "[KRITIK] korunan yol degisti: AGENTS.md"). Bu brief + allowlist o sonucu DEGISTIRMEZ; kapi `master`'a girdikten sonra gereken: dal `d-150-...` (yeni PR; PR kapatma kullanicinin), verifier kopyasi, bagimsiz review kaydi (`claude` | `human`; `AGENTS.md` korunan yol), `DECISION_LOG` satiri.
- `[CAPABILITY_GAP: verifier_taslagi_yok]` — `scripts/office_verifier_d150.ps1` YOK (`PARKED_DEPENDS_ON: #2`: sablon `office_verifier_d139.ps1` `master`'da yok).
- Yazim: madde 10 Turkce karakterlidir (kullanici metni birebir); `AGENTS.md`'nin geri kalani agirlikla ASCII. PR #2 sonrasi duzenlemede ASCII'ye cevrilip cevrilmeyecegi kullanici karari.
- Anlam: "Ilk 'evet'te dur" ifadesi (1) "Gerekli mi?" sorusunda da evet'te durmayi soyler; metin birebir alindi, netlestirme kullanicida.
- Windows'ta dogrulanmadi (yalniz belge).

## REDDEDILENLER
- Kurali `superagent/00_charter/` altina tasimak ya da `AGENTS.md`'nin baska bolumlerini kisaltmak: talimat disi (PR #2 sonrasi duzenlemede degerlendirilir).
- `D-150_REPORT.md`, QA self-report, verify kaydi, `DECISION_LOG` satiri: YAZILMADI (kullanici talimati: kapanis kaydini Devin yazmaz).
- Verifier `.ps1`: YAZILMADI (yukaridaki gap).

## CIKTI
Yollar ve olcumler PR #9 aciklamasinda. Commit (yalniz bu dalda) Devin; merge, verify, denetim: kullanici.
