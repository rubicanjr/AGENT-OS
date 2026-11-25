# D-172 REPORT — YEREL_KAPI (yerel ajan seridi icin mekanik koruma)

| Alan | Deger |
|---|---|
| Karar | D-172 YEREL_KAPI |
| Dal | `d-172-yerel-kapi` |
| Taban | `origin/master` (`87cf504b8fb92db57d2cfef371adaf6d0ad338c3`) |
| Faz A | `681349b` (ARCHITECT: claude — brief + allowlist + verifier; BUILDER DEGISTIRMEDI) |
| Faz B | BUILDER: devin |
| Tarih | 2026-11-25 |

**Beyan: commit/verify/denetim yapilmadi.** Verify kaydi, bagimsiz review kaydi, DECISION_LOG satiri yazilmadi; merge kullanicinindir. Bu rapordaki tum olcumler BUILDER'in yerel kosumudur, PASS sayilmaz (TRAP-T6); PASS yalniz CI'dan.

---

## 1. Artefakt olcumleri (Faz B)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---|---|---|---|
| `tools/yerel_kapi.py` | 198 | 200 | 2 | `218a0494e90ea1faa2d9cf20e780c219963ebe3abb28a6970444b7c62c1e34eb` |
| `scripts/hook_kur.ps1` | 52 | 60 | 8 | `3b77ed62b8eea8ee1a83739292ea1c7a1553e05769c841c24c9c3666994a32a1` |
| `AGENTS.md` | 137 | 140 | 3 | `e2a20b5162617db8510e3b7c553599fdc2952e3627bbbb6ba19bee631896f9a4` |
| `scripts/ci_regression.txt` | 16 | — | — | `5cc082b030a0ac5555dcfc05214dbac8db2c42f5b9f8a2cdaff9496d85271aa9` |
| `scripts/office_verifier_d172.ps1` | 113 | 115 | 2 | `fa0481602bb53de2314149043acd30bf90e0da6b2fbf6e18a3a6f5060acd0945` (ARCHITECT artefakti, DEGISTIRILMEDI) |
| `superagent/03_briefs/D-172_BRIEF.md` | 211 | — | — | `1dd2ae66c5df929bf52f52ba59743764f68e9ca6b5a06a3298d7c4aab472cc94` (ARCHITECT, DEGISTIRILMEDI) |
| `superagent/03_briefs/D-172_allowlist.json` | 62 | — | — | `60e50f65f73b0a66dd4f4576ccb2b0b458a0ea86f0e0ce94d5557c5003b9da4d` (ARCHITECT, DEGISTIRILMEDI) |

- `AGENTS.md` degisikligi: `git diff` olcumuyle **2 satir ekleme, 0 silme** (limit: en fazla 3). Yalniz §1 "Ajan-ozel" Kilo satirina bagli iki alt madde: (a) hook kurulu olmali, (b) repo disi enjekte talimat kaynaklari denetlenip DECISION_LOG'a beyan edilmeli.
- `scripts/ci_regression.txt` degisikligi: **tek satir ekleme** — sona `yerel_kapi <olculen>`; mevcut 15 satir degismedi. Review duzeltmeleriyle olculen sayi 24 oldu, satir olculen sayiya gore guncellendi (22 -> 24 -> 25; scope'taki `<olculen_sayi>` budur, asgari hic dusmedi, ilk eklenen satir disinda degisiklik yok, hicbir asgari dusmedi (`git diff` tek `+` satiri). Review'dan ONCE eklendi (D-168 O-1 gecikmesi tekrarlanmadi).
- Limit artisi YOK. `office_events.jsonl` SHA256 once/sonra ayni: `6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c` (journal'a yazilmadi).

## 2. Self-test sayimlari (yerel olcum, PASS sayilmaz)

| Olcum | Sonuc |
|---|---|
| `python3 tools/yerel_kapi.py --self-test` | **YEREL_KAPI SELFTEST PASS (25/25)**, exit 0 (review + kullanici kararlari sonrasi) |
| `python3 scripts/ci_gate.py --self-test` | **SELFTEST PASS (68/68)** — degismedi (durma kosulu tetiklenmedi) |
| `python3 tools/teslim_plan.py --self-test` | PASS (22/22) — regresyon zayiflamadi |
| `python3 scripts/verifier_copy_check.py` | COPY_CHECK PASS, `esit_kopya=12` |
| `python3 scripts/limit_scan.py <4 yol>` | 4/4 LIMIT_SCAN PASS |
| `python3 scripts/ci_gate.py --frozen-only` | FROZEN_VIOLATIONS=0 |

`bash scripts/ci_verify.sh` tam kosusu commit sonrasi olculdu; sonuc CI bolumunde.

## 3. Self-test vakalari (R1-R25)

Brief'in zorunlu R1-R18'i arti ek vakalar (dal adlari fiksturde D-900/d-900-x ile kuruldu; kip mantigi karar numarasina degil bicime baglidir):

| # | Vaka | Sonuc |
|---|---|---|
| R1 | `master` dalinda (staged bos) -> RED kip exit 1 | OK |
| R2 | `stable` dalinda -> exit 1 | OK |
| R3 | `d-900-x`, staged yol unfrozen'da -> exit 0 (KARAR) | OK |
| R4 | staged yol unfrozen'da degil -> exit 1, yol adiyla | OK |
| R5 | harf farki (`agents.md` vs `AGENTS.md`) -> exit 1 | OK |
| R6 | allowlist yok -> exit 2 | OK |
| R7 | allowlist bozuk JSON -> exit 2, traceback YOK | OK |
| R8 | allowlist `decision` farkli -> exit 2 | OK |
| R9 | KARAR'da journal staged -> exit 1 (unfrozen'da yazili olsa da) | OK |
| R10 | DOKUMAN: `superagent/x.md` -> exit 0 | OK |
| R11 | DOKUMAN: `tools/x.py` -> exit 1 (kacis yolu yok, TRAP-D172-C) | OK |
| R12 | DOKUMAN: kok `README.md` -> exit 0 | OK |
| R13 | DOKUMAN: journal staged -> exit 1 | OK |
| R14 | `.git` yok -> exit 2, ust depoya TIRMANMAZ | OK |
| R15 | dal `d-12-x` (uc hane degil) -> DOKUMAN kipi | OK |
| R16 | bosluklu/ASCII-disi yol -> kip kuralina gore, cokmez | OK |
| R17 | kaynakta kabuk kipi yok; git alt komutlari sinirli | OK |
| R18 | gecici dizin temizligi -> kalinti yok | OK |
| R19 | yeniden adlandirma (gercek git): silinen KAYNAK yol unfrozen disi -> exit 1 | OK |
| R20 | ayrilmis HEAD (detached) -> exit 2 | OK |
| R21 | KARAR'da staged bos -> exit 0 | OK |
| R22 | DOKUMAN: `docs/x.md` (izinli dizinler disi) -> exit 1 | OK |
| R23 | DOKUMAN kok kurali ci_gate hizasi: `NOTES.md` -> exit 1, `agentos...gunluk.md` -> exit 0 | OK |
| R24 | calisma agacindaki GEVSEK allowlist (stage edilmemis) yetki olamaz -> exit 1 | OK |
| R25 | hook fail-closed: kapi dosyasi yoksa `[DUR]` mesaji + exit 1, python cagrisindan ONCE (statik tarama) | OK |

R3-R9 ve R14 gercek `git init` + `git add` ile kurulan gecici depolarda olculdu (fikstur; kural yolu bu komutlari KULLANMAZ). R10-R13, R15-R16, R19-R22'nin bir kismi git ciktilari enjekte edilerek olculdu; R19 ayrica gercek git ile uctan uca olculdu (asagida).

## 4. Negatif kanit: mutasyon olcumu

Bes mutasyonun her biri yalniz kendi testini/testlerini kirdi (Linux'ta olculdu):

| Mutasyon | Kirilan testler | OK sayisi |
|---|---|---|
| M1 journal kontrolu kaldirildi | R9, R13 | 22/24 |
| M2 `--no-renames` kaldirildi | R19 | 23/24 |
| M3 RED kipi kaldirildi | R1, R2 (ilk olcumde R2 tesadufen geciyordu: RED'siz akista staged allowlist .md kuralina takiliyordu; R2'ye RED sarti eklendi, ikinci mutasyon turunda ikisi de kirildi) | 22/24 |
| M4 harf duyarsiz eslesme | R5 | 23/24 |
| M5 kok kurali ci_gate hizasiz (her kok *.md serbest) | R23 | 23/24 |
| M6 indeks yerine calisma agaci allowlist (SEC duzeltmesinin geri alinmasi) | R24 + R17 (tarama `show` cagrisinin kayboldugunu da yakaladi) | 22/24 |

R19'un gercek-git kaniti (Linux, git 2.56.0): bos `tools/eski.py` commit'lenip silinir, bos `tools/yeni.py` eklenirse `git diff --cached --name-only -z` (rename tespitiyle) **yalniz** `tools/yeni.py` basar; `--no-renames` ile **iki** yol da basar. Yani `--no-renames` olmadan donmus bir dosyanin yeniden adlandirma yoluyla silinmesi indeks ciktisinda gorunmezdi.

## 5. TRAP raporu

| TRAP | Olcum |
|---|---|
| D172-A (salt-okur) | `yerel_kapi.py` icindeki TUM git cagrilari asagida (§6). Dosya yazma cagrisi kural yolunda YOK; yazma yalniz self-test fiksturunde (gecici depo kurulumu, `tempfile.mkdtemp(dir=ROOT)`, sonunda silinir). |
| D172-B (kilitlememe) | R6/R7/R8 bozuk girdi vakalari exit 2 + acik mesaj, traceback YOK; `git()` cagri noktasi OSError/SubprocessError yakalar, timeout 60 sn. |
| D172-C (kacis yolu) | R11 (`tools/x.py` dokuman disi dalda exit 1) + R22 (`docs/x.md` exit 1) + M5 mutasyonu. |
| D172-D (hook ezmeme) | `hook_kur.ps1` mevcut `pre-commit` varsa exit 2 + uyari; yazma yalniz dosya YOKKEN. |
| T6 | Bu rapordaki olcumler yerel; PASS yalniz CI. |

## 6. TRAP-D172-A: `yerel_kapi.py` icindeki TUM git cagrilari

| Nokta | Alt komutlar | Rol |
|---|---|---|
| `git()` (kural yolu, tek cagri noktasi) | `symbolic-ref HEAD`, `diff --cached --name-only --no-renames -z`, `show :<allowlist>` | SALT-OKUR: dal adi, indeks ve indeksteki allowlist okunur |
| `fxgit()` (yalniz self-test fiksturu) | `init`, `add`, `commit` | gecici depo kurulumu; `kapi()` bunu cagirmaz |

Kaynak taramasi (R17): `shell=True` dizgesi kaynakta yok; `subprocess.run` cagri noktasi 2 (`git`, `fxgit`); yukaridaki alt komutlar disinda git cagrisi yok. Fiksturde `init`/`add`/`commit` yalniz gecici depo kurulumu icindir; R19'un imzalama etkilemesi GIT_CONFIG_COUNT env ile kapatildi (review ANALYSIS-2). Ag erisimi yok, baska komut yok.

## 7. Yorum / sapma beyanlari (brief'e uygulanan yorumlar)

1. **`symbolic-ref` secimi.** Brief dal adi okumayi buyuruyor ama komutu aciklamiyor. `git rev-parse --abbrev-ref HEAD` **dogmamis dalda** (ilk commit — hook'un tam da kritik oldugu an) exit 128 ile duser (`fatal: ambiguous argument 'HEAD'`; git 2.56.0'da olculdu). `git symbolic-ref HEAD` dogmamis dalda da `refs/heads/<dal>` dondurur; ayrilmis HEAD'de hata verir -> exit 2 (R20). Bu yuzden `symbolic-ref` secildi.
2. **`--no-renames` eklendi (kapsam genislemesi degil, sozlesme yorumu).** Brief staged yol kaynagini `git diff --cached --name-only -z` ("yalniz bu; calisma agaci degil") diye yaziyor. Aynaci yorumun amaci kaynagin indeks olmasi; ancak rename tespitiyle KAYNAK yol ciktiya girmez ve donmus dosyanin yeniden adlandirmayla silinmesi denetimden kacar (§4 kaniti). `--no-renames` kaynagi degistirmez (hala yalniz indeks), silme+ekleme olarak gosterir. Istenirse geri alinir; o durumda rename delik olarak DECISION_LOG'a yazilmali.
3. **`.md` harf duyarli.** `README.MD` reddedilir (guvenli yon: commit durur, insan bakar). Kacis riski yoktur.
4. **Fikstur dal adlari.** Brief R3-R9'u `d-172-x` diye yazar; testler D-170 `teslim_plan` gelenegindeki gibi yalıtık fikstur karari D-900/d-900-x ile kuruldu. Kip mantigi karar numarasina degil bicime bagli.
7. **DOKUMAN kok kurali ci_gate ile hizali (review ANALYSIS-1).** Brief "repo kokunde" diyor ve AGENTS.md satir 33 kuralina atifliyor; ci_gate `is_doc` kokte yalniz `README.md` ve `agentos[0-9]*.md` gunlugune izin veriyor. Yerel kapi CI'dan GEVSEK olamaz (aksi halde yerelde gecen commit CI'da kirmizi olurdu): kok kurali `is_doc` ile birebir hizalandi (GUNLUK_RE ayni desen). R23 olcer.
8. **SEC bulgusu UYGULANMADI (kullanici karari 2026-11-25).** sha256 sabitleme uc kapi kapisindan yalniz birini kapatip bakim yuku getiriyor; `--no-verify` (T6) ve `core.hooksPath` (T7) ayni siniftan ve kapatilamaz diye beyanli. Sonuc: `[CAPABILITY_GAP: hook_calisma_agaci_kodunu_kosturuyor]` olarak rapora ve DECISION_LOG'a yazilir.
6. **Allowlist indeks copiyasindan okunur (review SEC-1 duzeltmesi).** Brief allowlist'in okunacagini yazar, nereden okunacagini yazmaz. Calisma agacindan okuma, stage edilmemis gevsek allowlist ile kapiyi atlattiriyordu; `git show :<yol>` ile indeksteki (commit'in kendisini olusturan) surum okunur. Staged lenient allowlist commit icinde gorunur olur — CI kapsamina girer. Negatif kanit: M6 + R24.
5. **Bos indeks.** KARAR/DOKUMAN kipinde staged bossa exit 0 (ihlal yok); git bos commit'i zaten kendisi engeller. Brief bu vakayi yazmiyor (R1 yalniz RED'de bos staged'i olcer).
9. **BUG bulgusu fail-closed KALDI, mesaj duzeltildi (kullanici karari 2026-11-25).** Hook'un urettigi pre-commit: `tools/yerel_kapi.py` yoksa `[DUR] bu dalda D-172 yerel kapisi yok ...` + bilincli atlatma yolu yazip exit 1. Fail-open YAPILMADI (dosyayi silmek bypass olurdu). Islevsel kanit (Linux sh, hook govdesi birebir cikarilip kosuldu): dosya yok -> iki satir mesaj + exit 1; dosya var -> python cagrilir, cikis kodu aynen gecer (0 ve 3 olculdu). R25 statik taramayla regresyonda.

## 8. hook_kur.ps1 dogrulamasi

- Ilk satir `Set-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)` (INC-01). Placeholder YOK. BOM'suz UTF-8 yazim `[System.IO.File]::WriteAllText` + `UTF8Encoding::new($false)`.
- Mevcut `pre-commit` varsa USTUNE YAZMAZ: uyari + exit 2. `tools/yerel_kapi.py` yoksa exit 2. Kurulum sonrasi dogrulama satiri: yol + satir sayisi + `exit=0`.
- Hook icerigi: `python tools/yerel_kapi.py` + `exit $?` (cikis kodu aynen doner).
- **Olculmeyen:** Linux'ta `*.ps1` kosulamaz. *"yalniz CI windows job'unda dogrulandi (parse); gercek masaustunde kosulmadi."* Hook'un gercek git commit akisinda ateslenmesi hicbir CI'da olculmez — `.git/hooks` versiyonlanmaz; kullanicinin kurulumu acik adimdir.

## 9. CI sonuclari

(PR acildiktan sonra bu bolum head SHA ve run baglantisiyla doldurulur; asagida Faz B ilk push olcumu.)

## 10. CAPABILITY GAPS (DECISION_LOG'a gececek)

- `[CAPABILITY_GAP: repo_disi_yazma_korumasiz]` — T5. Repo ici hicbir mekanizma repo disina yazmayi goremez.
- `[CAPABILITY_GAP: hook_atlanabilir]` — T6/T7. `--no-verify` ve `core.hooksPath` hook'u atlar.
- `[CAPABILITY_GAP: hook_kurulumu_acik_adim]` — T8. `.git/hooks` versiyonlanmaz; yeni klonda hook yoktur.
- `[CAPABILITY_GAP: kilo_izin_politikasi_yok]` — Kilo yapilandirmasi bu kararda yazilmadi (sema olculemedi).
- `[CAPABILITY_GAP: context_mode_denetlenmedi]` — enjekte talimat blogu hala aktif; H3(b) kural koyar, uygulayici koymaz.
- `[CAPABILITY_GAP: hook_calisma_agaci_kodunu_kosturuyor]` — SEC bulgusu; kullanici karari 2026-11-25 ile kapatilmadi, beyan edildi.
- `[CAPABILITY_GAP: branch_protection_yok]` — acik.
- `[CAPABILITY_GAP: acu_olculemiyor]` — harcanan ACU oturum icinden olculemedi.

## 11. Durma kosullari kontrolu

| Kosul | Durum |
|---|---|
| `ci_gate --self-test` 68/68'in altina duserse DUR | 68/68 — degismedi, TETIKLENMEDI |
| `yerel_kapi.py` herhangi bir dosya yazarsa DUR | yazmiyor (§6) — TETIKLENMEDI |
| hook mevcut hook'u ezerse DUR | ezmez (exit 2, TRAP-D172-D) — TETIKLENMEDI |
| kip kurallari belirsizse DUR ve sor | belirsizlik kalmadi; yorumlar §7'de beyanli |
| limit asilirsa DUR | 185/200, 46/60, 137/140, 113/115 — asim yok |
