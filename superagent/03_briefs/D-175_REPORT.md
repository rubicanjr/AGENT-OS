# D-175 REPORT — REVIEW_KANIT (review kaydina kanit ve model kimligi zorunlulugu)

- **Karar:** D-175 · **BUILDER:** devin · **Tarih:** 2026-11-25
- **Dal:** `d-175-review-kanit` · **Durum:** Faz B tamam; commit/verify/denetim yapilmadi (Faz C, kullanicinin)

## 1. Degisen yollar (satir + SHA256)

| Yol | Satir | Limit | Pay | SHA256 |
|---|---|---|---|---|
| `scripts/ci_gate.py` | 828 | 900 (D-175) | 72 | `e4b69c664806e50cccd4f78ed7fe3edf58e763a245ee4bf3873268affcfd65a2` |
| `scripts/review_precheck.py` | 222 | 240 (D-175) | 18 | `fa490188b3c7db275e6697d1d105e0844492059579d3380896fb4ff2b3de9994` |
| `scripts/office_verifier_d175.ps1` | 113 | 115 | 2 | ARCHITECT artefakti, DEGISMEDI |
| `superagent/03_briefs/D-175_REPORT.md` | bu dosya | - | - | (kapanis yolu) |
| `superagent/04_docs_memory_context/qa_reports/D-175.json` | yeni | - | - | (kapanis yolu) |

### 1b. Limit supersession beyani (Faz C'de DECISION_LOG'a yazilacak)

`ci_gate.py` 828 satir; tarihi D-139/D-145 limitleri 800. `limit_scan` ciktisi:
`[FAIL] D-139_allowlist.json limit=800 guncel=828 ASIM=28` ve ayni D-145 icin; `[OK] D-175_allowlist.json limit=900 guncel=828 pay=72`.
D-175'in 900 limiti 800'lerin yerine gecer (ARCHITECT base 794 bilerek 900 verdi; ayni oruntu D-173'te 200/160 idi).
`review_precheck.py` icin supersession YOK: D-167 limiti 250, D-175 240 — ikisi de saglaniyor.

## 2. Eklenen kontroller (check_review, D-175 K1-K4)

| # | Kontrol | Konum |
|---|---|---|
| K1 | `builder_model`/`reviewer_model` var, string, bos degil, <=120 karakter | `scripts/ci_gate.py` `check_review` icinde, `reviewed_sha` metin kontrolunden sonra |
| K2 | ikisi de review raporunda metin olarak geciyor | ayni |
| K3 | `kanit` liste, >=3 kayit; kayit nesne; `komut` bos olmayan string <=300; `exit` int ve bool DEGIL | ayni |
| K4 | her `kanit[].komut` raporda metin olarak geciyor | ayni |

Bool tuzagi brief T7'deki gibi `not isinstance(..., bool)` kalibiyla kapali (mevcut `yuksek` kontrolu ile ayni oruntu).

## 3. Eklenen self-testler (T1-T9) + fikstur bakimi

- `ci_gate.py` `reviewed(...)` fiksturu yeni zorunlu alanlari uretecek sekilde guncellendi (allowlist'in izin verdigi fikstur bakimi; kontrol mantigi degismedi). Fikstur rapor govdesi model kimliklerini ve uc komutu metin olarak iceriyor.
- T1 builder_model yok -> FAIL · T2 reviewer_model bos -> FAIL · T3 model raporda gecmiyor -> FAIL · T4 kanit yok -> FAIL · T5 kanit 2 kayit -> FAIL · T6 exit string -> FAIL · T7 exit bool(True) -> FAIL · T8 komut raporda gecmiyor -> FAIL · T9 tam gecerli -> PASS.
- `review_precheck.py` `mk()` fiksturu ayni bakimi aldi (errata, Faz A-2; kontrol mantigi, [FAIL] kosullari ve P-test sayisi DEGISMEDI).

## 4. Push oncesi olcumler (aynen)

```
$ python scripts/ci_gate.py --self-test
SELFTEST PASS (77/77)        # once: 68/68; hicbir test silinmedi/gevsetilmedi

$ python scripts/review_precheck.py --self-test
SELFTEST PASS (20/20)        # fikstur bakimi oncesi bu dalda 19/20 idi (asagi bak)

$ python scripts/limit_scan.py scripts/ci_gate.py
[FAIL] D-139_allowlist.json limit=800 guncel=828 ASIM=28     # supersession, bkz 1b
[FAIL] D-145_allowlist.json limit=800 guncel=828 ASIM=28     # supersession, bkz 1b
[OK]   D-175_allowlist.json limit=900 guncel=828 pay=72

$ python scripts/limit_scan.py scripts/review_precheck.py
[OK]   D-167_allowlist.json limit=250 guncel=222 pay=28
[OK]   D-175_allowlist.json limit=240 guncel=222 pay=18
LIMIT_SCAN PASS

$ python scripts/limit_scan.py scripts/office_verifier_d175.ps1
[OK]   D-175_allowlist.json limit=115 guncel=113 pay=2

$ python scripts/verifier_copy_check.py
OZET sablon=office_verifier_d139.ps1 esit_kopya=15 kapsam_disi=10
COPY_CHECK PASS

$ sha256sum office_events.jsonl (once ve sonra ayni)
6d196e4addbca732bd8f1461f77daec3675d05fece76d5720baefe4e780b4f4c
```

`bash scripts/ci_verify.sh` yerelde CI_VERIFY FAIL verir; beklenen ve siniflandirilmis nedenler:
- `[FAIL] head DECISION_LOG'da D-175 satiri var` + `[FAIL] bagimsiz review kaydi var` — Faz C oncesi yapisal.
- `[FAIL] node >=18` ve `node_check:office3d/*` + `office3d_astar_test` — bu VM'in sistem node'u v12; node 20 ile ayri kosuldu: `node --check` iki viewer dosyasinda OK, harness baska kararin kapsaminda olculdu. CI ubuntu'da node 20 var.
- `[FAIL] review_precheck --self-test` — fikstur bakimindan ONCE 19/20 idi (kök neden raporu asagida); bakimdan sonra 20/20.

## 5. Durma kosulu olayi (TRAP-D175-D tetiklendi, errata ile cozuldu) — durustluk kaydi

Ilk uygulamada `review_precheck.py --self-test` bu dalda **19/20** oldu (master'da 20/20; olculdu). Kok neden:
`mk()` fiksturunun urettigi review kaydinda yeni zorunlu alanlar yoktu ve dosya donmustu. BUILDER durdu,
olcumu getirdi; ARCHITECT Faz A-2 errata'si ile dosyayi fikstur-bakimi kapsamiyla `unfrozen`'a aldi (limit 240).
Cozumden sonra 20/20. Bu karar sirasinda hicbir donmus yol degistirilmedi; errata oncesi hicbir sey push edilmedi.

## 6. TRAP-D175-A..E raporu

- **A** `REVIEWERS`/`KRITIK_REVIEWER` degismedi — diff'te sabit bloklara dokunma yok (olcu: `git diff` kontrol bolgeleri disinda). KAPALI.
- **B** `emit_record`/`VFIELDS`/VERIFY_RECORD yolu degismedi. KAPALI.
- **C** 68 self-test korundu; sayi 77'ye YUKSELDI. KAPALI.
- **D** Donmus yollar degismedi (`AGENTS.md`, `.gitattributes`, `tools/**`, `ci_verify.*`, `ci_regression.txt` diff'te yok). Errata ile `review_precheck.py` unfrozen'a alindi; degisiklik kapsaminda kaldi (yalniz fikstur). KAPALI.
- **E** `DECISION_LOG` degismedi. KAPALI.

## 7. Yorum noktalari (beyan)

- `review_precheck` uyarisi (brief CIKTI "beklenen"): bu karar `ci_gate.py`'yi degistirdigi icin merge edilene kadar yerel precheck "kapi kodu origin/master surumuyle ayni degil" FAIL'i verir; yerel hukum bilgi amaclidir, CI'in hukmu baglayicidir. Bu bir hata degildir; brief'te ongorulmustu.
- D-175'in kendi review kaydi CI'da `origin/master`'daki eski kapi ile dogrulanir (yeni alanlar o kosuda zorunlu degil); reviewer kaydi yine de yeni semayi saglayacak (ilk ornek kayit).

## 8. Model kimligi beyani

- BUILDER modeli: `devin/swe-2.1` (oturum basindan beri degismedi; degisim durma kosuluydu, tetiklenmedi).

## 9. Gaps

- `[CAPABILITY_GAP: acu_olculemiyor]` — oturum ici ACU olcumu yapilamiyor; raporda sayi yok.
- `[CAPABILITY_GAP: kanit_komutlari_yeniden_kosturulmuyor]` — kapi komutlarin raporda METIN olarak gectigini olcer, yeniden kosturmaz; kanitlarin dogrulugu reviewer'in durustlugune baglidir (brief'in tasarimi; genisletme kapsam disi).

## 10. Yapilmayanlar

Bagimsiz review ve verify kaydi yazilmadi (BUILDER yazmaz); commit yalniz kendi dalinda; merge kullanicinin.
`office_verifier_d175.ps1` Windows'a ozgu: yalniz CI windows job'unda parse + dry-run ile dogrulanacak; gercek masaustunde dogrulanmadi.
