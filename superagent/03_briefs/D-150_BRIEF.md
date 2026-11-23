# D-150 BRIEF — AGENTS.md §2.10 "yeni kod yazmadan once sor" kurali + boyut dusurme (docs)

## KARAR ID
D-150 · `AGENTS.md` §2'ye madde 10: yeni kod yazmadan once dort soru (gerekli mi / repoda var mi / stdlib-vanilla JS / platform ozelligi). Kod YOK.
ID: kullanici onayi 2026-11-23 08:34 TR ("D-150 numarasi onaylandi"). Onceki PR #9 (dal `docs-agents-precode-rule`) yerine bu dal (`d-150-agents-precode-rule`, taban `master @ 29095fb`).

## ROL
ARCHITECT + BUILDER: Devin. Is onayi: kullanici mesajlari 2026-11-23 00:30, 01:46, 08:34 ve 08:51 TR.
VERIFIER: CI. COMMITTER: kullanici (Devin merge ETMEZ). Bagimsiz review: YAPILMADI (PR `needs-independent-review`).

## HEDEF
1. Tum ajanlarin okudugu sozlesmeye, gereksiz kod yazimini onleyen bir karar sirasi eklemek.
2. Kullanici siniri: birlesik `AGENTS.md` <= 15500 bayt (sert sinir 16384'e pay). Olculen: 16378 -> 15490 bayt.

## KANIT
- Kullanici talimati; kural metni kullanicinin cumlesidir, ASCII'ye cevrildi (dosya duzeni ASCII; kullanici 08:25 "ASCII kalsin"). Kelime degismedi.
- Olcum (`master @ 29095fb`): `AGENTS.md` 16378 bayt. Kural (246 bayt) eklenince 16624. Yani kural metni tamamen silinse bile 15500 hedefi tutmaz; mevcut metinden cikarma ZORUNLU.
- Bu dalda: `AGENTS.md` 130 satir, 15490 bayt, SHA256 `9357fbb833dc0d481f3a0467e19275299fb6182e73c9f12d22b8ad5597522509`.
- Dis referans / kod kopyasi YOK.

## DONDURULMUS
`AGENTS.md` §1, §1b, §6, §7 (rol, otonom mod, yasaklar, guvenlik): 0 satir degisti. `tools/**`, `scripts/**`, `office3d/**`, `superagent/00_charter/**`, `office_events.jsonl`.

## TRAP LISTESI
T1 donmus=0 satir · T4 olculmeyen sayi yok · T5 limit payi (10 bayt, kullanici sinirina gore; sert sinira 894) · T6 BUILDER verify/commit/denetim YAPMAZ · T10 kanit iceriden.
Ek yasaklar (kullanici): merge yok; review / kapanis kaydi, QA kaydi, `DECISION_LOG` satiri yazilmaz; allowlist JSON ve verifier YOK (08:34, madde 1).

## LIMIT + HEDEF
`AGENTS.md` <= 15500 bayt (kullanici), < 16384 (sert). Olculen 15490.

## ARTEFAKT LISTESI (tek tek sayili)
1. `AGENTS.md` — +1 satir (§2 madde 10), -14 satir (asagidaki cikarmalar), 1 baslik kisaldi (numstat bunu +1 -1 sayar).
2. `superagent/03_briefs/PROCESS_RULES.md` — sona madde 8 ve 9 (AGENTS.md eski §10'un BASKA YERDE OLMAYAN iki maddesi buraya tasindi).
3. `superagent/03_briefs/D-150_BRIEF.md` — bu dosya.

### AGENTS.md'den cikarilanlar (toplam 1134 bayt; her biri icin kuralin kaldigi yer)
| # | Cikarilan | Bayt | Kural / bilgi nerede kaldi |
|---|---|---|---|
| 1 | Bas kisim: "Kaynak: Qwen ... sohbeti" satiri | 102 | `superagent/00_charter/ASSISTANT_OPERATING_SPEC.md` satir 3 (AGENTS.md satir 4 oraya isaret eder) |
| 2 | §4 basligi: " ve gercek durum kaynaklari" (baslik `## 4. Repo haritasi` oldu; #3 ile birlikte) | 27 | bilgi tasimaz |
| 3 | §4: "Durum her zaman olculur: ..." satiri | 134 | §2.1, §2.7, §3 Faz A-1/A-2. KISMI: `git log --oneline -10` ifadesi baska yerde YOK |
| 4 | §5: "Regresyon seti: office_control, ... fleet" | 199 | `scripts/ci_regression.txt` (tek kaynak; §5 CI maddesi isaret eder) |
| 5 | §10 basligi + "Commit'siz yamanin git checkout ile kaybi" | 114 | §6 YASAK; PROCESS_RULES #3 |
| 6 | §10 "Verifier izin listesini elle kopyalamak" | 83 | §3 Faz A-4; PROCESS_RULES #1 |
| 7 | §10 "Bir ajan donmus dosyaya dokundu" | 84 | §6 YASAK, TRAP T1; ASSISTANT_OPERATING_SPEC satir 33 |
| 8 | §10 "Pano durum kanali degildir" | 68 | TASINDI: PROCESS_RULES #8 |
| 9 | §10 "Testlerin gercek journal'a yazmasi" | 89 | §4 (journal satiri), §5 (gecici journal), TRAP T7 |
| 10 | §10 "Uzun oturumda (>150k token)" | 102 | TASINDI: PROCESS_RULES #9 |
| 11 | §10 "BUILDER'in verifier'i kendisi kosmasi" | 132 | §1 ("BUILDER kendi olcumunu PASS sayamaz ...") |
Not: §10 tamamen kalkti; `AGENTS.md` artik §9 ile biter. Satir bayt sayilari satir sonu dahil; bos satirlar toplama dahil.

## SELF-TEST LISTESI
Calistirilabilir kod yok; self-test YOK. Olculenler: bayt sayisi (yukarida); `git diff --numstat origin/master -- AGENTS.md` = `2 15`.
Duzeltme (Devin Review bulgusu, `0bf19af` sonrasi): §3 Faz A-2'deki "(D-132/D-133 D-134 icinde kapandi)" notu ilk surumde cikarilmisti; `DECISION_LOG.md` bu iki numarayi ICERMEDIGI icin (olculdu: 0 eslesme) not GERI KONDU. Yerine §4 basligi kisaltildi.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: korunan_yol_allowlistsiz]` — `AGENTS.md` korunan yoldur (`scripts/ci_protected_paths.txt`) ve dokuman dizini sayilmaz. Karar kapisi (`scripts/ci_gate.py` @ `29095fb`) allowlist + verifier olmayan dalda iki kontrolde FAIL verir: "yalniz dokuman dizinlerinde *.md degisebilir" ve "korunan yol yalniz karar ID'li dal + allowlist + verifier ile degisebilir". Kullanici karari (08:34, madde 1) allowlist'siz acmakti; "allowlist'siz PASS" olcumu yalniz PR #6 (D-146) icindi. Yesil icin gereken: `D-150_allowlist.json` + `scripts/office_verifier_d150.ps1` (D-139 kopyasi) + bagimsiz review kaydi (`claude` | `human`) + `DECISION_LOG` D-150 satiri (son ikisini Devin yazmaz). Guncel CI sonucu PR aciklamasinda.
- Cikarma #3 kismi tekrardir (yukarida). Kullanici isterse geri alinir; o durumda baska 116+ bayt gerekir.
- Anlam: "Ilk 'evet'te dur" ifadesi (1) "Gerekli mi?" sorusunda da evet'te durmayi soyler; metin kullanicinin, netlestirme kullanicida.
- Windows'ta dogrulanmadi (yalniz belge).

## REDDEDILENLER
- Kural metnini kisaltmak: yetmez (KANIT), kullanici cumlesi korundu.
- §1 / §1b / §6 / §7'den kisaltma: guvenlik metni, PR #2'de bagimsiz denetimden gecti; dokunulmadi.
- `D-150_allowlist.json`, verifier `.ps1`: YOK (kullanici karari 08:34, madde 1).
- `D-150_REPORT.md`, QA self-report, verify kaydi, review kaydi, `DECISION_LOG` satiri: YAZILMADI (Devin yazmaz).

## CIKTI
Yollar ve olcumler PR aciklamasinda. Commit (yalniz bu dalda) Devin; merge, denetim: kullanici.
