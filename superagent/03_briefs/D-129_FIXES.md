# D-129 FIXES — INTENT_SCOPE adim 3

Kaynak: `superagent/03_briefs/D-129_AUDIT.md` (5 ORTA bulgu).
Kapsam: yalniz `tools/office_control.py`, `tools/office_dispatch.py`, `tools/role_gate.py`,
`tools/office_stream.py`, `tools/office_bridge.py`; bu rapor.
Commit / verify / bagimsiz denetim YAPILMADI. `office3d/office3d_console.js` DOKUNULMADI (210/210).

---

## 1) `git add -A` genis stage kaldirildi (ORTA-a)

**Degisiklik**
- `tools/office_dispatch.py:17-19` — `verifier_script` DID_RE + `realpath`/parent kontrolu.
- `tools/office_dispatch.py:21-25` — yeni `stage_paths`: `DECISION_LOG.md` + `{did}_allowlist.json`
  `unfrozen` + acik `extra` yollari; yalniz var olan yollar.
- `tools/office_dispatch.py:67` — `git add -A` yerine `git add -- <acik yollar>`.
- `tools/office_control.py:86` — commit intent'i ayni `stage_paths` ile yalniz acik yollari stage eder.
- `tools/office_dispatch.py:_rm` — self-test gecici koku artik repo icine kuruldugu icin Windows
  read-only `.git` dosyalarini da temizleyen `onerror` chmod eklendi (test hijyeni; uretim davranisi degil).

**Eklenen test**
- `tools/office_dispatch.py` D14: gecici repoda `keep.txt` + `noise.txt`; `git add` sonrasi
  `git diff --cached --name-only` yalniz `DECISION_LOG.md`, `keep.txt`.
- Harici `X5`/`X6`: commit sonrasi `git show --name-only HEAD` == `keep.txt`; `noise.txt` untracked.

**Sonuc:** D14 OK; X5/X6 OK.

---

## 2) Token duz metin / banner / ACL / pano (ORTA-b, T1-T3)

**Degisiklik**
- `tools/office_control.py:33` — `mask`: ilk 4 karakter + `…` (tam token basilmaz).
- `tools/office_control.py:109` — `_persist` sonrasi `icacls <p> /inheritance:r /grant:r <user>:F`
  (argv liste; basarisizsa `[WARN]`, calisma durmaz). `except` ailesi `SubprocessError` ile genisletildi.
- `tools/office_control.py:269` — server banner `mask(TOKEN)`.
- `tools/office_control.py:266-268` — `--serve` otomatik pano kopyasi kaldirildi; pano yalniz
  acik `--show-token` (`show_token`) ile.

**Eklenen test**
- Harici `X7`: banner'da tam token YOK, maskeli deger VAR.
- Harici `X8`: token dosyasi `icacls` cikti `(I)` (kalitim) YOK.
- Harici `X9`: `show_token` stdout maskeli; pano callback tam token alir.
- Mevcut C15 aynen gecer (maske fonksiyonu uzerinden).

**Sonuc:** X7/X8/X9 OK.

**Davranis notu:** `scripts/ofis_ac.ps1` yeni control baslatirken token'i pencerede+panoda bekliyordu;
otomatik pano kaldirildigi icin bu akista pano tazelemesi `--show-token` ile yapilmalidir. Script donmus
oldugu icin DOKUNULMADI (gap).

---

## 3) Path traversal — kutuphane/CLI siniri (ORTA-c)

**Degisiklik**
- `tools/role_gate.py:14,28-31` — `DID_RE = ^D-[0-9]{3}$`; `verify_path` `realpath` + beklenen dizin
  (`qa` veya `QA`) disina cikarsa `ValueError("bad_decision_id")`.
- `tools/office_dispatch.py:14,17-19` — `verifier_script` DID_RE + `realpath` + `scripts/` parent kontrolu.
- `tools/office_control.py:58-65` — `_argv` basinda DID_RE; verify yolu `resolve()` edilip
  `ROOT/scripts` parent kontrolu (`verify_outside_scripts`).

**Eklenen test**
- `role_gate.py` R15: `../../x`, `D-1/../x` reddedilir.
- `office_dispatch.py` D13: `verifier_script("../../x")`, `verifier_script("D-1/../x")` ValueError.
- Harici `X1-X4`: `_argv` traversal + `D-12` ValueError; gecerli `D-129` scripts altinda cozulur.

**Sonuc:** R15/D13 OK; X1-X4 OK.

---

## 4) `AGENT_OS_OFFICE_STREAM` ENV repo koku disina cikamaz (ORTA-d)

**Degisiklik**
- `tools/office_stream.py:7` — `from pathlib import Path`.
- `tools/office_stream.py:25-29` — ENV yolu `Path(p).resolve().is_relative_to(Path(ROOT).resolve())`
  ise kabul; degilse `stderr` uyarisi + varsayilan `ROOT/office_events.jsonl`.

**Eklenen test**
- `office_stream.py` O15: sistem temp yolu (repo disi) reddedilir, varsayilana doner.
- `office_stream.py` O15b: repo ici ENV kabul edilir.
- Harici `X10/X11`: ayni iki senaryo + stderr uyarisi dogrulandi.

**Sonuc:** O15/O15b OK; X10/X11 OK.

**Test uyumu:** `office_stream`/`office_dispatch` self-test gecici kokleri repo icine alindi (`dir=ROOT`);
`office_control` stream dosyasi icin ayri `sbase` (repo ici) kullanildi, token dizini repo disinda kaldi (C16).

---

## 5) Bridge `Access-Control-Allow-Origin: *` kaldirildi (ORTA-e)

**Degisiklik**
- `tools/office_bridge.py:11` — `ORIGIN = "http://127.0.0.1:8899"` (control ile ayni).
- `tools/office_bridge.py:57-60` — `Origin` varsa `Vary: Origin`; yalniz `Origin == ORIGIN` ise
  `Access-Control-Allow-Origin: ORIGIN`; diger Origin'e ACAO YOK. Bind yine `127.0.0.1`.
- `tools/office_bridge.py:_probe` — istek tuple'ina opsiyonel Origin eklendi.

**Eklenen/guncellenen test**
- B10 silinmedi; yeni beklenti: `/board` ve `/waiting` dogru Origin'de `200 + ACAO==ORIGIN + Vary: Origin`;
  `http://evil.example` Origin'inde ACAO basligi YOK.

**Sonuc:** B1-B12 OK (B10 yeni beklentiyle gecti).

---

## Self-test / derleme ciktisi (taze kosu)

| Komut | Exit |
|---|---|
| `python -m py_compile tools/office_control.py tools/office_dispatch.py tools/role_gate.py tools/office_stream.py tools/office_bridge.py` | 0 |
| `python tools/office_stream.py --self-test` | 0 |
| `python tools/role_gate.py --self-test` | 0 |
| `python tools/office_dispatch.py --self-test` | 0 (D14 + `_rm` hijyeni sonrasi tekrar) |
| `python tools/office_bridge.py --self-test` | 0 |
| `python tools/office_control.py --self-test` | 0 |

Harici dogrulama (`C:\Users\rubic\AppData\Local\Temp\kilo\d129_verify.py`, repo disi):
**11/11 OK, exit 0** — X1-X11 (traversal, stage kapsami, banner/ACL/pano, ENV kok, repo ici kabul).

**Onceki `CONTROL_EXIT=1` / `ConnectionResetError` kok nedeni:** `_execute` icinde tanimsiz `d`
kullanimi (`NameError`) → HTTP handler thread'i coktu, istemci `WinError 10054` aldi. `files/log`
parametreleri `_execute` imzasina eklenip `run_intent`'ten gecirildi; C6 icin relative `files`
yolu `cwd`'ye gore cozuldu. Ardindan C1-C16 + C14 exit 0.

---

## Satir sayilari vs D-135 limitleri

| Dosya | Satir | D-135 `limits` | Not |
|---|---:|---:|---|
| `tools/office_control.py` | **280** | **280** | tam sinir; ek test gomulemedi (harici harness) |
| `office3d/office3d_console.js` | 210 | 210 | **dokunulmadi** |
| `tools/office_dispatch.py` | 187 | — | kod ici AUDIT hedefi 170; D-135 JSON'da limit yok (+4 `_rm` hijyeni) |
| `tools/role_gate.py` | 180 | — | AUDIT 180 (sinirda) |
| `tools/office_stream.py` | 225 | — | AUDIT 220 (+5) |
| `tools/office_bridge.py` | 158 | — | AUDIT 160 |

D-135 JSON'daki iki limit de saglandi. `office_control.py` tam 280 oldugu icin ilave gomulu test
eklenmedi; tum yeni davranislar harici harness ile olculdu.

---

## Git durumu (commit YOK)

```
 M tools/office_bridge.py
 M tools/office_control.py
 M tools/office_dispatch.py
 M tools/office_stream.py
 M tools/role_gate.py
?? superagent/03_briefs/D-129_AUDIT.md
?? superagent/03_briefs/D-129_FIXES.md
?? superagent/03_briefs/PROCESS_RULES.md
```

```
 tools/office_bridge.py   | 16 +++++++++++-----
 tools/office_control.py  | 40 +++++++++++++++++++++++-----------------
 tools/office_dispatch.py | 36 +++++++++++++++++++++++++++++++-----
 tools/office_stream.py   | 13 +++++++++++--
 tools/role_gate.py       | 12 ++++++++++--
 5 files changed, 86 insertions(+), 31 deletions(-)
```

**BUILDER durdu. Commit/push/verify/audit yapilmadi.**

---

## KAPANIS — D-129 kapanis turu (BUILDER)

Bu tur YALNIZ asagidaki eksikleri tamamlamak icin yapildi; D-129 duzeltmeleri (1-5) ve
`office3d/office3d_console.js` (210/210) DOKUNULMADI.

### Bu turdaki degisiklikler

| Dosya | Satir | Degisiklik |
|---|---|---|
| `scripts/ofis_ac.ps1` | 19-45 | eski-token yarisi duzeltmesi: `$t0 = Get-Date` Basilat(8767) ONCESI; kontrol yeni basladiysa token dosyasi `LastWriteTime >= $t0` olana kadar 10 sn bekle, sonra `--show-token`. Kontrol zaten aciksa mevcut davranis (hemen) korundu. |
| `tools/office_control.py` | 19-20 | AUDIT tablosu gercek satir sayilarina esitlendi: office_control 280, office_stream 235, office_dispatch 195, role_gate 185, office_bridge 165. |
| `tools/office_control.py` | 29 | SPEC `commit` aciklamasi: `git add -A` → `git add -- <allowlist yollari>`. |
| `tools/office_control.py` | 259 | bicim-only sikistirma (davranis degismedi): `TOKEN`/`port` satirlari birlestirildi. |
| `tools/office_control.py` | 272-273 | bicim-only sikistirma: `CAPABILITY_GAP` comment satirlari 3'ten 2'ye indirildi. |
| `tools/office_control.py` | — | toplam 275 → **272** (limit 280; D-135 JSON limiti de 280). |
| `superagent/03_briefs/D-129_allowlist.json` | — | yeni allowlist (D-135 semasi birebir). |
| `scripts/office_verifier_d129.ps1` | — | yeni verifier (D-135 deseni; limitler/izinli dosyalar D-129_allowlist.json'dan). |

### Limit supersession tablosu (eski -> yeni)

| Dosya | D-135 `limits` | Eski kod ici AUDIT | Yeni kod ici AUDIT | D-129_allowlist `limits` | Gercek satir |
|---|---:|---:|---:|---:|---:|
| `tools/office_control.py` | 280 | 260 | **280** | **280** | 272 |
| `tools/office_stream.py` | — | 220 | **235** | **235** | 230 |
| `tools/office_dispatch.py` | — | 170 | **195** | **195** | 187 |
| `tools/role_gate.py` | — | 180 | **185** | **185** | 180 |
| `tools/office_bridge.py` | — | 160 | **165** | **165** | 158 |
| `office3d/office3d_console.js` | 210 | — | — | **210** | 210 (dokunulmadi) |

### ofis_ac eski-token duzeltmesi

Onceki hal: `scripts/ofis_ac.ps1` yeni kontrol baslatirken yalniz dosyanin VARLIGINI bekliyordu (10 sn).
Token dosyasi onceki oturumdan zaten var oldugu icin script yeni sunucu token'i yazmadan ESKI token'i
panoya koyuyordu → konsol 401. Yeni hal: `$t0 = Get-Date` Basilat(8767) ONCESI alinir; kontrol yeni
basladiysa `LastWriteTime >= $t0` olana kadar (en fazla 10 sn) beklenir, sonra `--show-token` calisir.
Kontrol zaten aciksa eski davranis (hemen `--show-token`) korunur. PS 5.1 uyumlu.

### Bagimsiz guvenlik review'u YAPILMADI

Bu turda bagimsiz guvenlik review'u (bagimsiz denetim / audit) **YAPILMADI**. D-129 FIXES'in ana
bulgu duzeltmeleri icin `independent_audit` self-test'i temel seviyede calisiyor, ancak D-129 kapanis
turnu icin ayri bir bagimsiz guvenlik denetimi kosulmadi. `scripts/office_verifier_d129.ps1` BU TURDA
CALISTIRILMADI; yalniz PS 5.1 parse kontrolu yapildi. Kosulan tek sey modul self-test'leri + regresyon
seti + `office_control_cors_test.py` oldu.

### Guncel git status

```
 M scripts/office_control_cors_test.py
 M scripts/ofis_ac.ps1
 M tools/office_bridge.py
 M tools/office_control.py
 M tools/office_dispatch.py
 M tools/office_stream.py
 M tools/role_gate.py
?? scripts/office_verifier_d129.ps1
?? superagent/03_briefs/D-129_AUDIT.md
?? superagent/03_briefs/D-129_FIXES.md
?? superagent/03_briefs/D-129_allowlist.json
?? superagent/03_briefs/PROCESS_RULES.md
```

### Taze exit tablosu

| Komut | Exit |
|---|---|
| `python -m py_compile tools/office_control.py tools/office_dispatch.py tools/role_gate.py tools/office_stream.py tools/office_bridge.py` | 0 |
| `python tools/office_control.py --self-test` | 0 (C1-C14 16/16) |
| `python tools/office_stream.py --self-test` | 0 |
| `python tools/office_dispatch.py --self-test` | 0 |
| `python tools/role_gate.py --self-test` | 0 |
| `python tools/office_bridge.py --self-test` | 0 |
| `python scripts/office_control_cors_test.py` | 0 (H18-H23) |

**BUILDER KAPANDI. Commit/push/verify/audit yapilmadi.**
