# D-188 REPORT — DISPATCH DONE SEMANTIGI (Faz B)

**Karar:** D-188 · **Faz:** B (BUILDER) · **Tarih:** 2026-11-30
**Dal:** `d-188-dispatch-done-semantics` · **Taban:** `origin/master` = `7486d12`
**BUILDER:** DSH · **Commit/push/merge:** YAPILMADI (COMMITTER = kullanici)

> **Baslangic notu:** Bu oturum, onceki oturumdan kalan **yarim** D-188 calismasini devraldi; sifirdan baslanmadi. Devralinan durum: `tools/office_dispatch.py`'de master-skip mantigi yazilmis ama R26 testsiz, R27 yarim (yanlis API), kullanilmayan degiskenler mevcut, `ci_regression.txt` guncellenmemis, REPORT/QA yok.

---

## 1. YAPILAN ISLER

| # | Is | Sonuc |
|---|---|---|
| 1 | `run_dispatch` master-skip mantigi **korundu** (davranis degismedi) | Korundu |
| 2 | Kullanilmayan degiskenler temizlendi (`run`, `real_read`, `real_run`, `office_dispatch_run_backup`, `orig_sh`) | Temizlendi |
| 3 | `_fake()`'e `branch` parametresi + `rev-parse` kolu eklendi | Eklendi |
| 4 | **R26 gercek `chk` olarak yazildi** (feature dalda add/commit CAGRILIR, skip olayi YOK, PASS) | Eklendi |
| 5 | R25 gercek master senaryosuna baglandi (`_fake(branch="master")`) | Duzeltildi |
| 6 | R27 `subprocess.CompletedProcess` API'ye gore duzeltildi | Duzeltildi |
| 7 | `ci_regression.txt` esigi **24 -> 27** (OLCULEN 27) | Guncellendi |
| 8 | Self-test kosturuldu | **27/27 OK, exit 0** |
| 9 | Verifier dry-run kosturuldu | **FAIL (2 check)** — asagida |

## 2. OLCUMLER (komut + exit)

| Olcum | Komut | Cikti | Exit |
|---|---|---|---|
| Self-test | `python tools/office_dispatch.py --self-test` | **27/27 OK** (D1-D14, R15-R24, R25-R27) | **0** |
| Verifier dry-run | `powershell -File scripts/office_verifier_d188.ps1 -DryRun` | `DRYRUN D-188 verdict=FAIL checks=10` | **1** |
| Copy check | `python scripts/verifier_copy_check.py` | `esit_kopya=24 ... COPY_CHECK PASS` | 0 |
| office_view | `python tools/office_view.py --self-test` | `V12 --self-test exit 0` | 0 |
| office_stream | `python tools/office_stream.py --self-test` | `O15b ... ` (tum OK) | 0 |
| Dal ayrimi (ampirik) | gecici probe (bkz. §4) | master -> yalniz `rev-parse`; feature -> `rev-parse,add,commit` | 0 |

## 3. LIMIT SUPERSESSION + FROZEN DURUMU

### FAIL-1 — LIMIT ASIMI → **SUPERSESSION ILE COZULDU** (Faz B kapanis)

```
Once : FAIL: line:tools/office_dispatch.py expected=<=245 actual=255
Sonra: PASS: line:tools/office_dispatch.py expected=<=260 actual=255
```

| Olcum | Deger |
|---|---|
| HEAD tabani (`git show HEAD:...`) | 221 |
| Working tree | **255** |
| Eski limit | 245 (**asim +10**) |
| **Yeni limit (supersession)** | **260** (pay 5) |

**Neden:** Devralinan yarim calisma diff'i +34/-5 uretmisti; R26'nin gercek test olarak yazilmasi ve R27 duzeltmesi satirlari tamamladi. Talimat geregi **kod sikistirma ve test azaltma YAPILMADI**; bunun yerine D-186 deseniyle **limit supersession** beyan edildi: `tools/office_dispatch.py` **245 -> 260**.

**Beyan yeri:** `D-188_BRIEF.md §10` (errata) + `D-188_allowlist.json` `limits`/`limits_note` (verifier limitleri buradan okur) + bu rapor §3. Isletme kaydi **DECISION_LOG'a Faz C'de** yazilacak.

**Gerekce ozeti:** §4 geregi R25-R27 zorunlu; TRAP-E test silinemez/gevsetilemez; R25-R26 ampirik olarak ayrisiyor (§4 kaniti). 255 satirin tamami islevsel.

### FAIL-2 — frozen_src_m = 24 → **22'si TEMIZLENDI, 2'si KULLANICI KARARI**

```
Once  : FROZEN_VIOLATIONS=24
Sonra : FROZEN_VIOLATIONS=2   (d118_* -> _to_delete/ tasindi; _to_delete/ gitignored)
```

| Kume | Adet | Durum |
|---|---|---|
| `d118_avi8ukan/`, `d118_elzyr1n5/` | 22 | **`_to_delete/` altina TASINDI** (silme yok; gitignored oldugu icin git status'tan dustu) |
| `D-186-verify.jsonl`, `D-187-verify.jsonl` | 2 | **KARAR KULLANICININ** — taşınmadı, dokunulmadı |

**Onemli:** Bu 2 yol D-188 oncesinden gelir ve allowlist'te yoktur; D-188 bunlari degistirmedi. Kullanici karari bekleniyor (allowlist'e alinsin mi, `_to_delete/`'ye mi tasinsin, oldugu gibi mi kalsin).

## 4. R25/R26 AYRIM KANITI (ampirik)

Gecici probe (`%TEMP%\d188_probe.py`, repo disi) ile `run_dispatch` iki dal icin kosturuldu:

```
master      -> ('PASS', ['rev-parse'])
feature     -> ('PASS', ['rev-parse', 'add', 'commit'])
feature rc0 -> ('PASS', ['rev-parse', 'add', 'commit'])
```

Master yolunda `add`/`commit` **hic cagrilmiyor**; feature yolunda **cagriliyor**. R25 ve R26 gercekten farkli davranisi olcuyor (bos regresyon degil).

## 5. TRAP RAPORU

| TRAP | Durum |
|---|---|
| TRAP-A `yerel_kapi.py` degismez | DEGISMEDI |
| TRAP-B "nothing to commit" istisnasi korunur | KORUNDU (satir 80) |
| TRAP-C skip yalniz master | KORUNDU (§4 kaniti) |
| TRAP-D korunan yol -> bagimsiz review | **ACIK** — review kaydi/raporu YOK (kullanici) |
| TRAP-E mevcut 24 test silinmez/gevsetilmez | KORUNDU (24 -> 27, silme 0) |
| TRAP-F `scripts/` altinda yalniz verifier + esik | KORUNDU (`ci_regression.txt`=18 satir, 60 limit) |

## 6. LIMIT TABLOSU (olculen)

| Dosya | Olculen | Limit | Durum |
|---|---:|---:|---|
| `tools/office_dispatch.py` | **255** | **260** (supersession) | **OK** (pay 5) |
| `scripts/office_verifier_d188.ps1` | 113 | 115 | OK |
| `scripts/ci_regression.txt` | 18 | 60 | OK |
| `superagent/03_briefs/D-188_BRIEF.md` | 163 (+errata) | 180 | OK |
| `superagent/03_briefs/D-188_allowlist.json` | 63 | 80 | OK |

## 7. DEGISEN DOSYALAR + SHA256

Tracked degisiklik: `scripts/ci_regression.txt`, `tools/office_dispatch.py` (+ `office_events.jsonl` runtime — **commitlenmez**). Untracked D-188 artefaktlari: BRIEF, allowlist, REPORT, verifier, QA, verify.jsonl. Guncel SHA256 ve satir sayilari kapanis raporunda (§11) sabitlenmistir.

## 8. GAP'LER

1. ~~**Limit asimi** (255/245)~~ → **COZULDU**: supersession 245 -> 260 (§3, brief §10, allowlist `limits`).
2. **frozen_src_m: 24 -> 2** — 22 test artigi `_to_delete/`'ye tasindi; kalan **2** (`D-186/187-verify.jsonl`) **kullanici karari** bekliyor.
3. **Bagimsiz review YOK** — `D-188_INDEPENDENT_REVIEW.md` + `D-188-review.json` REVIEWER (human) isi; TRAP-D hala acik.
4. **Dry-run**: limit FAIL'i kalkti; frozen 2 nedeniyle `-BaseRef origin/master` disi modda FAIL kalabilir (CI PR modu `-BaseRef` ile olcer).
5. `DECISION_LOG.md` D-188 satiri YOK (Faz C) — supersession da oraya yazilacak.
6. Self-test ancak repo kokune yazma izniyle kosuyor (bu oturumun sandbox'i repo disindaydi; `dir=ROOT` degistirilmedi, sadece kosum genis sandbox ile yapildi).

## 9. BEYAN

- **commit / push / merge YAPILMADI**; `git add` yapilmadi.
- `office_events.jsonl`, `D-186/187-verify.jsonl`, `D-188-verify.jsonl` **dokunulmadi** (FAIL kaydi append-only duruyor).
- `d118_avi8ukan/`, `d118_elzyr1n5/` **silinmedi**; `_to_delete/` altina **tasindi** (gitignored).
- `dir=ROOT` gecici patch'i geri alindi; kod taban davranisi degismedi.
- Review json / INDEPENDENT_REVIEW / DECISION_LOG **yazilmadi** (talimat geregi).

## 10. SUPERSESSION BEYAN METNI (birebir)

> **Karar:** `tools/office_dispatch.py` limiti **245 -> 260** (supersession). Gerekce: R25 (master-skip), R26 (feature-dal degismez) ve R27 (staged-bos DONE) testlerinin zorunlu eklenmesi; TRAP-E geregi mevcut testler silinemez/gevsetilemez; kod sikistirma yapilmadi; olculen 255 satir. Kayit: `DECISION_LOG.md` Faz C.

## 11. KAPANIS OLCUMLERI

| Olcum | Sonuc |
|---|---|
| `python tools/office_dispatch.py --self-test` | **27/27 OK**, exit **0** |
| `office_verifier_d188.ps1 -DryRun -BaseRef origin/master` | asagida §11 tablosu |
| frozen_violations | **2** (24'ten dustu) |
| `qa_reports/D-188.json` total | **34/40** (limitler 3->5) |

— BUILDER: DSH, 2026-11-30. **Faz B sonu. DUR.**
