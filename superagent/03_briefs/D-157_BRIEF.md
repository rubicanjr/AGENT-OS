# D-157 BRIEF — AGENT_PACKAGER_SELFTEST: `agent_packager --self-test` master'da cokuyor (yalniz kayit, DUZELTME YOK)

## KARAR ID
D-157 · `tools/agent_packager.py --self-test` `FileNotFoundError` ile coker; arac bugunku skill'i paketleyemez. Bu dosya yalniz bulguyu kaydeder.

## ROL
ARCHITECT: Devin (kullanici karari 2026-11-23 10:30: "D-157 olarak ayri karar kaydi ac, yalniz brief, duzeltme yok"). BUILDER: YOK (bu kararda kod yazilmadi). COMMITTER: kullanici.

## HEDEF
Bulguyu, olcumunu ve duzeltme seceneklerini kaydetmek. Kod, test, paket ve skill DEGISMEZ. Duzeltme ayri onay ister.

## KANIT
Olcum: `master @ 29095fb`, Linux, Python 3.10.12 (bu oturum).

| Olcum | Sonuc |
|---|---|
| `python3 tools/agent_packager.py --self-test` | exit 1, `[OK]` satiri 0; `FileNotFoundError: ... '/tmp/d100_agent_package.json'` (`tools/agent_packager.py:129`) |
| Self-test girdisi | `superagent/05_skills/skill_premium_elevation.md` (`tools/agent_packager.py:126`), yani repodaki CANLI skill dosyasi |
| `validate()` kosulu (`tools/agent_packager.py:47-50`) | frontmatter'da `allowed-tools` VE `metadata.crossmind_skill_type` ister |
| Skill frontmatter'i (`master`, satir 1-10) | `name, description, version, license, skill_type, precedence_policy, verbosity, platforms`; iki alan YOK |
| Paket surumu (`tools/agent_packager.py:97`) | sabit `"version": "1.0.0"`; skill'in `version` alani okunmaz |
| Repodaki paket (`agent_packages/skill_premium_elevation.agent_package.json`) | `version` 1.0.0, `system_prompt` 19165 karakter, eski v1 govdesi |
| CI | `agent_packager` `scripts/ci_regression.txt`'te YOK; `scripts/` ve `.github/` altinda atif yok -> hata CI'da gorunmez |

Mekanizma: `validate()` False -> `Packager.pack()` `None` doner ve dosya yazmaz (`:91-93`) -> `self_test()` donus degerine bakmadan `open(out)` cagirir (`:129`) -> cokme. Yani self-test "paket uretilemedi" yerine yigin izi verir.

Ne zaman bozuldu: skill frontmatter'i `282f61b` (D-113, 2026-11-20, "premium v2") ile v2 sablonuna gecti; `tools/agent_packager.py` en son `b22f71f` (D-112, 2026-11-20) ile degisti. Self-test'in D-113'ten once gectigi bu oturumda OLCULMEDI `[UNVERIFIED]` (cikarim: git gecmisi + `validate()` kosulu).

Dogrulama deneyi (gecici kopya, repoya girmedi): skill kopyasinin frontmatter'ina iki alan eklenince arac paket uretti ve `tools/skill_lint.py` PASS verdi. Bu, nedenin bu iki alan oldugunu destekler.

## DONDURULMUS
Her sey. Bu PR yalniz bu dosyayi ekler.

## TRAP LISTESI
T1 donmus=0 satir · T4 olculmeyen iddia `[UNVERIFIED]` etiketli · T6 BUILDER verify/commit/denetim yapmadi · T9 test gevsetilmedi (dokunulmadi) · T10 kanit iceriden. Digerleri: kapsam disi.

## LIMIT + HEDEF
YOK (kod yok).

## ARTEFAKT LISTESI (tek tek sayili)
1. `superagent/03_briefs/D-157_BRIEF.md` — bu dosya.
Allowlist, verifier, rapor, QA, DECISION_LOG satiri: YOK (docs-only kayit; kapanis kayitlarini Devin yazmaz).

## SELF-TEST LISTESI
YOK. Duzeltme kararinda onerilen testler:
- P1: v2 frontmatter'li skill paketlenir, exit 0.
- P2: paket `version` alani skill'in `version` alanina esittir.
- N1: zorunlu alani eksik skill -> self-test yigin izi DEGIL, acik FAIL satiri + exit 1.
- N2: self-test canli skill dosyasina degil, kendi sabit fixture'ina bagli (skill degisince self-test bozulmaz).
- CI: `agent_packager` `scripts/ci_regression.txt`'e eklenir (asgari OK sayisiyla).

## CAPABILITY GAPS
- `[CAPABILITY_GAP: agent_packager_v1]` arac v2 / v3 sablonlu skill'i paketleyemez; paket surumu skill surumunu izlemez. D-152'de K1 bu yuzden uc dosyada olculdu (PR #13).
- Windows'ta OLCULMEDI (yalniz Linux).
- Diger skill dosyalarinin araci gecip gecmedigi OLCULMEDI.

## REDDEDILENLER / SECENEKLER (karar kullanicinin)
- (a) Araci v2 sablonuna uyarla: `validate()` v2 alanlarini kabul eder, `version` skill'den okunur, self-test fixture'a baglanir. `tools/**` degisir; brief + allowlist + bagimsiz review ister.
- (b) Skill frontmatter'ina eski iki alani geri ekle: arac degismez, ama v2 sablonu ile celisir ve surum sorunu kalir.
- (c) Ajan paketleme katmanini emekliye ayir: paket dosyasi ve arac kaldirilir / arsivlenir.
Bu kararda hicbiri uygulanmadi.

## CIKTI
Yalniz bu dosya. Commit (yalniz bu dalda) Devin; merge ve karar: kullanici.
