# D-150 BRIEF — AGENTS.md §2.10 "kod yazmadan once" kurali (Scope Ladder atfi) + boyut dusurme (tasima, silme yok)

## KARAR ID
D-150 · `AGENTS.md` §2'ye madde 10: kod yazmadan once `skill_premium_elevation.md` Scope Ladder'ina atif (tek satir). Boyut icin metin SILINMEZ, ayri dosyaya tasinir + atif kalir. Kod YOK.
ID: kullanici onayi 2026-11-23 08:34 TR. Onceki PR #9 (dal `docs-agents-precode-rule`) yerine bu dal (`d-150-agents-precode-rule`, taban `master @ 29095fb`).
Bu surum kullanici karari 2026-11-23 09:44 TR'ye goredir ve dalin onceki surumunun (`86cb261`: metin cikarma) YERINE gecer.

## ROL
ARCHITECT + BUILDER: Devin. Is onayi: kullanici mesajlari 2026-11-23 00:30, 01:46, 08:34, 08:51 ve 09:44 TR.
VERIFIER: CI. COMMITTER: kullanici (Devin merge ETMEZ). Bagimsiz review: YAPILMADI (PR `needs-independent-review`).

## HEDEF
1. Tum ajanlarin okudugu sozlesmeye, gereksiz kod yazimini onleyen karar sirasini tek satirlik atifla eklemek (tek kaynak: skill dosyasindaki Scope Ladder).
2. Kullanici siniri: `AGENTS.md` <= 15500 bayt (sert sinir 16384'e pay). Olculen: 16378 -> 15402 bayt.
3. Hicbir metin kaybolmaz: tasinan her bayt yeni dosyada durur.

## KANIT
- Kural metni kullanicinin cumlesidir (09:44), ASCII'ye cevrildi (dosya duzeni ASCII; kullanici 08:25 "ASCII kalsin"). Basina madde numarasi "10." eklendi; kelime degismedi.
- Atfin hedefi var: `superagent/05_skills/skill_premium_elevation.md` satir 24, baslik `## Scope Ladder (sirayla sor, ilk EVET'te dur)` (`master @ 29095fb`).
- Olcum (`master @ 29095fb`): `AGENTS.md` 16378 bayt. §10 = 671 bayt; yerine gelen atif satiri 72 bayt; yeni kural 137 bayt -> 15916 bayt. Yani yalniz §10'u tasimak 15500'u TUTMAZ (416 bayt fazla); kullanici karari geregi ikinci bir bolum tasindi.
- Ikinci tasima: §3 "TRAP listesi (her brief)" paragrafi, 592 bayt; yerine gelen atif satiri 78 bayt -> 15402 bayt.
- Bu dalda: `AGENTS.md` 136 satir, 15402 bayt, SHA256 `f90f9c9f81106419beda664eb2c8df96f1bd1e007f4d2bd69350d455b449a564`.
- Dis referans / kod kopyasi YOK.

## DONDURULMUS
`AGENTS.md` §1, §1b, §4, §5, §6, §7, §8, §9 ve bas kisim: 0 satir degisti (olculdu, asagida). `tools/**`, `office3d/**`, `superagent/05_skills/**`, `superagent/03_briefs/PROCESS_RULES.md`, `office_events.jsonl`; `scripts/**` (verifier kopyasi haric); `superagent/00_charter/**` (iki yeni dosya haric).

## TRAP LISTESI
T1 donmus=0 satir · T4 olculmeyen sayi yok · T5 limit payi (98 bayt, kullanici sinirina gore; sert sinira 982) · T6 BUILDER verify/commit/denetim YAPMAZ · T10 kanit iceriden.
Ek yasaklar (kullanici): merge yok; review / kapanis kaydi, QA kaydi, `DECISION_LOG` satiri yazilmaz; `AGENTS.md`'den metin SILINMEZ.

## LIMIT + HEDEF
`AGENTS.md` <= 15500 bayt (kullanici), < 16384 (sert). Olculen 15402.

## ARTEFAKT LISTESI (tek tek sayili)
1. `AGENTS.md` — +3 satir, -10 satir (`git diff --numstat origin/master` = `3 10`). Uc degisiklik:
   - §2'ye madde 10 (yeni, 137 bayt): `10. Kod yazmadan once: superagent/05_skills/skill_premium_elevation.md Scope Ladder (ilk EVET'te dur; dogrulama/guvenlik/test kisilmaz).`
   - §10 (baslik + bos satir + 7 madde, 671 bayt) yerine tek satir: `Bilinen tuzaklar: superagent/00_charter/PITFALLS.md (her brief'te oku).`
   - §3 TRAP listesi paragrafi (592 bayt) yerine tek satir: `TRAP listesi (T1-T16): superagent/00_charter/TRAP_LIST.md (her brief'te oku).`
2. `superagent/00_charter/PITFALLS.md` — YENI, 973 bayt: 4 satir baslik/kaynak + §10'un bayt-esit kopyasi.
3. `superagent/00_charter/TRAP_LIST.md` — YENI, 948 bayt: 4 satir baslik/kaynak + TRAP paragrafinin bayt-esit kopyasi.
4. `superagent/03_briefs/D-150_allowlist.json` — YENI.
5. `scripts/office_verifier_d150.ps1` — YENI: `office_verifier_d139.ps1`'in `D-139` -> `D-150` kopyasi.
6. `superagent/03_briefs/D-150_BRIEF.md` — bu dosya.
Geri alinanlar (dalin onceki surumune gore): bas kisimdaki "Kaynak: Qwen ..." satiri, §4 basligi ve "Durum her zaman olculur" satiri, §5 "Regresyon seti" satiri GERI KONDU; `PROCESS_RULES.md` madde 8-9 GERI ALINDI (o dosya artik `master` ile ayni; iki madde `PITFALLS.md`'de duruyor).

## SELF-TEST LISTESI
Calistirilabilir kod yok. Tek seferlik betikle olculenler (hepsi True / exit 0):
- R1 `PITFALLS.md` sonu == `master` `AGENTS.md` §10 (671 bayt, bayt-esit).
- R2 `TRAP_LIST.md` sonu == `master` `AGENTS.md` TRAP paragrafi (592 bayt, bayt-esit).
- R3 Bu daldaki `AGENTS.md`'den uc yeni satir cikarilinca kalan == `master` `AGENTS.md`'den iki tasinan blok cikarilinca kalan (bayt-esit). Yani baska hicbir bayt degismedi.
- R4 `cmp <(sed 's/D-150/D-139/g' scripts/office_verifier_d150.ps1) scripts/office_verifier_d139.ps1` -> esit.
- R5 `wc -c AGENTS.md` -> 15402.

## CAPABILITY GAPS
- `[CAPABILITY_GAP: tasinan_metin_otomatik_yuklenmez]` — `AGENTS.md` ajanlara otomatik yuklenir; `PITFALLS.md` ve `TRAP_LIST.md` yalniz ajan atfi izlerse okunur. TRAP T7-T16'nin kurallari `AGENTS.md` §4, §6, §7, §8'de de yazili (T7 journal, T13 bagimlilik, T14 localStorage, T16 token); T1-T6 `BRIEF_TEMPLATE.md`'de de var. §10 maddelerinin ikisi ("pano durum kanali degildir", "uzun oturum") artik YALNIZ `PITFALLS.md`'de.
- Ikinci tasinan bolumu (TRAP listesi) Devin secti; kullanici "baska bir bolum" dedi, hangisi oldugunu belirtmedi. Gerekce: tek paragraf, 15500'e yetiyor, icerigi baska bolumlerde en cok tekrar eden bu. Alternatif: §8 (584 bayt) ya da §6 PowerShell yazim kurallari (429 bayt, tek basina YETMEZ).
- Yeni kural bir skill dosyasina atif yapar; skill dosyasi degisirse / tasinirsa atif kopar. Bunu olcen otomatik denetim YOK.
- Karar kapisi: `AGENTS.md`, `superagent/00_charter/**`, `scripts/**` korunan yol -> bagimsiz review kaydi + `DECISION_LOG` D-150 satiri olmadan `gate` KIRMIZI kalir (Devin yazmaz).
- Windows'ta dogrulanmadi (yalniz belge + verifier kopyasi; CI windows job'u dry-run kosar).

## REDDEDILENLER
- Metin silme (dalin onceki surumu): kullanici karari 09:44 ile reddedildi.
- Kullanicinin onceki dort soruluk kural cumlesi: yerine tek satirlik atif (09:44).
- `D-150_REPORT.md`, QA self-report, verify kaydi, review kaydi, `DECISION_LOG` satiri: YAZILMADI (Devin yazmaz).

## CIKTI
Yollar ve olcumler PR aciklamasinda. Commit (yalniz bu dalda) Devin; merge, denetim: kullanici.
