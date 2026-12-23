# D-238 DELTA REVIEW — dfbc9c9..0350414

## Gercek Durum (kanita bagli)

Delta iki dosyadan olusuyor: `superagent/03_briefs/D-238_REPORT.md` ve `tools/office_control.py`
(`git diff --name-status` ciktisi). Ikisi de `D-238_allowlist.json` `unfrozen` listesinde; frozen/allowlist
disi yol YOK. Uretim davranisi bu delta'da DEGISMEDI: `_guide` (tools/office_control.py:57-62) ve
`ERROR_GUIDANCE` tablosu (23-54) bayt-ayni; degisiklik yalniz C45 self-test'inin tarama bolgesinde
(654-664). HTTP kodlari ve error degerleri bu delta'da dokunulmadi -> yeni exposure yok.

Olctugum gercekler:
- `tools/office_control.py` = 691 satir, sha256 `b94338ad38dec6810a9cebe632f3fb7a13b2e4b4b50d9a0a5ef38805e966a5b2`
  -> D-238_REPORT.md'deki "691 satir / sha256:b94338ad38dec681" olcumu DOGRU (T3 ihlali yok).
- Tablo anahtarlari (23-54) = 30 adet; uretim bolgesindeki (55-691) error literalleri birlesimi = 30 adet,
  `donmus45` kumesiyle birebir. Yani tarama bos kume karsilastirmasi degil.
- `git_` dislamasi `git_*_failed` desenine daraltildi (663); dosyada tek dinamik literal `git_add_failed` (647).
- `scripts/ci_regression.txt:1` = `office_control 41`; dosyadaki `chk(` sayisi 51 (taban kuculmedi, pay birakildi).
- `python3 tools/office_control.py --self-test` KOSULMADI (sandbox salt-okunur kurali reddetti) -> self-test
  yargisi UNVERIFIED (kosulmadi); asagidaki tum davranis iddialari statik okumaya dayanir.

## A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Donmus error degerinin uretimden sessizce silinmesi | tools/office_control.py:654-664 (C45) | `donmus45` 30'lu kume + tam-dosya regex taramasi | Self-test iddia literalleri tarama bolgesinde kaldigi icin kismi totoloji (O-1) |
| Kapi atlatma: CI yesil ama sozlesme bozuk | scripts/ci_verify.sh self-test adimi -> C45 | C45 | O-1 ile ayni: bazi degerler icin FAIL uretilemez |
| Kayit butunlugu: olculmemis iddianin "olculdu" yazilmasi | superagent/03_briefs/D-238_REPORT.md:36-38 | yok (beyan) | O-2 |
| Regresyon tabaninin sessizce dusurulmesi | scripts/ci_regression.txt:1 | ci_gate taban kuculemez kurali | Taban 41 < gercek 51 -> 10 test sessizce silinebilir (D-1, pre-existing desen) |
| Frozen/allowlist disi dosya gizli degisimi | delta geneli | ci_gate `frozen_src_m=0`, `--no-renames` | Bu deltada yok (2/2 dosya allowlist'te) |
| Kullanici makinesinde istenmeyen kod (token/subprocess/egress) | bu delta | - | Bu delta uretim kodu degistirmiyor; yeni yuzey yok |
| Tablo bolgesinin silinmesiyle testin fail-open'a donmesi | tools/office_control.py:656 | `str.index` -> ValueError -> self-test cokme | Fail-closed (kabul edilebilir) |

## B) Bulgular

### Onceki bulgularin durumu
- **O-3 (C45 totolojisi)** — KISMEN KAPANDI. Tablo bolgesi (23-54) ve `donmus45` satiri (654) artik tarama
  disi (656-657). Ancak tarama bolgesi 55-691 oldugu icin self-test iddia satirlari hala taranıyor; bu yuzden
  totoloji tamamen kalkmadi (asagida O-1).
- **O-4 (`git_` dislamasi cok genis)** — KAPANDI. tools/office_control.py:663 `not (x.startswith("git_") and
  x.endswith("_failed"))`; dosyada `git_` onekli tek literal `git_add_failed` (647) oldugu icin filtre artik
  gercekten dar.
- **r2-O-2 (C45 mekanik dondurma)** — KAPANDI (mekanik dondurma var), fakat tarama bolgesi kusuru O-1 olarak
  ACIK kaliyor.

### Yeni bulgular

**O-1 · ORTA · tools/office_control.py:657-664** — C45 tarama bolgesi self-test iddia literallerini iceriyor;
frozen deger korumasi kismen totolojik.
Senaryo: bir BUILDER `unauthorized` uretim noktasini (reject/`"error": "unauthorized"`) silerse, literal
`"unauthorized"` hala C39 iddiasinda (`b35.get("error") == "unauthorized"`, satir ~639) bulundugu icin `lit45`
kumesi `donmus45` ile esit kalir ve C45 PASS verir -> CI yesil, donmus sozlesme sessizce bozulmus olur. Ayni
durum `kind_not_allowed` (C38 iddiasi) ve `git_add_failed` (C42) icin de gecerli. `bad_detail` gibi yalniz uretim
bolgesinde gecen degerler icin test gercekten olcer.
Duzeltme: tarama bolgesini self_test fonksiyonu oncesinde kes (`ham45[:ham45.index("def self_test")]`) ya da
iddia satirlarini da disla; negatif testi (uretim noktasini sil -> FAIL) CI'da kalici bir test olarak yaz.
Not: Bu sinif kusur master'da zaten vardi (onceki surum tabloyu da taradigi icin tam totolojikti); bu PR
exposure'i AZALTIYOR. Bu nedenle YUKSEK degil, D-241 karar adayi.

**O-2 · ORTA · superagent/03_briefs/D-238_REPORT.md:36-38** — "Negatif dogrulama olculdu: uretim noktasindan
bad_detail veya unauthorized silinirse C45 FAIL veriyor (totoloji yok)" iddiasi `unauthorized` icin YANLIS.
Senaryo: yukaridaki O-1 nedeniyle `unauthorized` silindiginde C45 FAIL vermez; iddia olculmemis/yanlis bir
olcum olarak kayda gecmis (T1/T3 sinifi). `bad_detail` icin iddia dogru olabilir (UNVERIFIED, kosulmadi).
Duzeltme: iddiayi deger bazinda ayir ("bad_detail icin olculdu; unauthorized icin C39 iddiasi nedeniyle
olculemez") ya da once O-1'i duzeltip negatif testi tekrar kos; rapor satirini olcum ciktisiyla degistir.
Not: Bu bir kayit iddiasidir; operator kayit butunlugu esigini YUKSEK sayarsa eskalasyon operatorun kararidir.

**D-1 · DUSUK · scripts/ci_regression.txt:1** — Taban `office_control 41`, gercek `chk(` sayisi 51.
Senaryo: 10 test sessizce silinse kapi yine yesil kalir (INC-06 "pay birak" deseninin bilinen bedeli).
Duzeltme: tabani gercek sayima yaklastir (or. 48-50) ya da tabani otomatik turet.

## Kapsam-disi mimari gozlemler (D-24x adaylari, bu PR'in kusuru degil)
- `[CAPABILITY_GAP: branch_protection_yok]` beyani dogru ve guncel: merge disiplini platformca zorlanmiyor.
- `[CAPABILITY_GAP: ci_tanimi_pr_icinden]` beyani dogru: `pull_request` olayinda workflow/olcum betikleri PR
  surumudur; bu PR workflow'a dokunmuyor, dolayisiyla bu PR'da risk artisi yok.
- `[CAPABILITY_GAP: review_kaydi_builder_yazar]` / D-220: review kaydinin kokeni mekanik olarak kanitlanamaz;
  bu delta review'in kendisi, korunan yola (`tools/office_control.py`) review sonrasi dokunuldugu icin
  §1b kosul 4'un dogru isledigini gosteriyor.
- Squash-merge sonrasi `reviewed_sha`'nin master tarihinde bulunmamasi yapisal sonuctur; bulgu sayilmadi.
- Onceki tur sayimlari: yuksek=0 orta=2 dusuk=1 (bu turdaki bagimsiz olcum; verdict-disi bicim).

## C) Sonuc

YUKSEK: 0 ORTA: 2 DUSUK: 1

Incelenen tam SHA: `0350414035c5a9cbacc570a5dc1217370ac83f38` (base `origin/master`, delta tabani
`dfbc9c9edd8b05997e8bc4280e93872f72ce2f1f`).

Merge tavsiyesi: **YUKSEK bulgu yok; merge'e engel yok.** Bu delta uretim davranisini degistirmiyor ve
exposure'i azaltiyor (O-3/O-4 kapandi). O-1 ve O-2 icin kapanis commit'inde yalniz rapor duzeltmesi (O-2) ve
D-241 adayi kaydi beklenir; O-1'in duzeltmesi ayri bir karar (D-241) olarak planlanmali. Merge karari
operatorundur (§1b C-1).

## D) KANIT

komut: git diff --name-status dfbc9c9edd8b05997e8bc4280e93872f72ce2f1f..0350414035c5a9cbacc570a5dc1217370ac83f38 | exit: 0
komut: grep -n "ERROR_GUIDANCE\|GIT_STEP_GUIDANCE\|def _guide\|def _err\|donmus45\|kaynak45\|ham45\|tbl45" tools/office_control.py | exit: 0
komut: sed -n '20,66p' tools/office_control.py | exit: 0
komut: wc -l tools/office_control.py | exit: 0
komut: grep -n "_guide(" tools/office_control.py | exit: 0
komut: sha256sum tools/office_control.py | exit: 0
komut: sed -n '55,691p' tools/office_control.py | grep -oE 'reject\("[a-z_]+"\)|"(bad_[a-z]+|reserved_[a-z_]+|kind_not_allowed|decision_mismatch)"' | sort -u | tr '\n' ' ' | exit: 0
komut: sed -n '23,54p' tools/office_control.py | grep -oE '^    "[a-z_]+"' | tr -d ' "' | sort | tr '\n' ' ' | exit: 0
komut: grep -nE '"error": *"git_[a-z_]+"' tools/office_control.py | head -20 | exit: 0
komut: sed -n '55,691p' tools/office_control.py | grep -oE '"error": *"[a-z_]+"' | sort -u | tr '\n' ' ' | exit: 0
komut: sed -n '630,665p' tools/office_control.py | exit: 0
komut: grep -n "office_control" scripts/ci_regression.txt | exit: 0
komut: grep -c "chk(" tools/office_control.py | exit: 0
komut: python3 tools/office_control.py --self-test 2>&1 | tail -6 | exit: REDDEDILDI (salt-okunur kural; kosulmadi, UNVERIFIED)

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
