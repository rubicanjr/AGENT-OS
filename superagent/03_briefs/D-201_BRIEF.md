# D-201 BRIEF — REVIEW_PREP: insan reviewer icin review hazirlama/dogrulama araci

## Hedef
Korunan-yol PR'larinda insan review kaydinin hazirlanmasi bugun elle: sha kopyalama, hash hesaplama,
kanit listesi, LF/CRLF, sema alanlari. Her adim hata uretiyor (D-199'da yanlis dal + yanlis hash +
eksik sema alanlari + eksik sha metni — hepsi yasandi). Bu karar, hazirlik mekanigini tek araca
indirger: `tools/review_prep.py`.

## Sinir (ne DEGIL)
- Arac hukum YAZMAZ: scaffold'da INSAN_HUKUM_TODO birakir; isaret dururken finalize FAIL.
- Arac commit/push YAPMAZ; reviewer kaydini insan commitler (kural aynen).
- ci_gate, registry, korunan-yol listesi DEGISMEZ; gate gevsetilmez. Arac kapinin istemci aynasi.
- Reviewer kimligine burunmez: reviewer her zaman `human`; arac kimlik secmez/degistirmez.

## Kapsam
- `tools/review_prep.py` (yeni, 254 satir): --prepare / --finalize / --self-test.
- Dogrulama cekirdegi ci_gate.py D-175 kurallarinin istemci aynasi: decision_id, yuksek int-0,
  reviewer defteri + kritik, builder formati + alt-kimlik yasagi, session_url url_tipi,
  reviewed_sha md'de metin, modeller md'de metin, kanit >=3 + komutlar md'de + exit'ler 0.
- Git dogrulamalari: yanlis dal tespiti, reviewed_sha bayatlik/degisim tespiti.
- Hash git blob semantigiyle (LF) — CRLF tuzaGi kapali.
- Kanit komutlari GERCEKTEN kosulur, exit kodlari oldugu gibi yazilir; exit!=0 -> finalize FAIL.
- Idempotent: prepare var olan dosyanin uzerine yazmaz (--force haric).

## Test
16 self-test: 1 pozitif + 15 negatif (TODO, yanlis id, float yuksek, sahte reviewer, alt-kimlik,
eksik alan, sha metni yok, kanit<3, exit!=0, komut md'de yok, CRLF/LF hash, yanlis dal, url ihlali).

## Risk
- Arac insanin yerine dusunmez; yanlis kullanim riski scaffold'un acik uyarisina ve TODO fail-closed'a bagli.
- Kalan risk: insan TODO'yu silip gercek inceleme yapmadan hukum yazabilir — bu aracla engellenemez,
  yalnizca mekanik hatalar kapanir; durustluk yukumlulugu insanda kalir (beyan).

## TRAP
T2 (olcumden once hukum yok), T6 (builder kendi olcumunu PASS sayamaz — PASS yalniz CI), T8 (fail-closed).

## Guncel Kapsam (Delta-3 — F01..F07 konsolidasyon)
- `tools/review_prep.py`: 479/480 satir (mevcut limit korundu; supersession yok), 40/40 self-test.
- CLI: `--prepare|--finalize D-NNN [--force] [--reviewer=human] [--builder=...] [--builder-model=...] [--kanit='...']`.
- F01: `sys.executable` + dogrudan argv (shell/shlex yok); F02: whitelist'li `--kanit` (`>=3` sert); F03: scaffold/parser ayri satir; F04: korunan yolda `kritik=True` + `--builder`; F05: fd-guvenli + `O_NOFOLLOW` Lock; F06: symlink/traversal reddeden `export_tree` + sabit commit'ten `derive_kanit`.
