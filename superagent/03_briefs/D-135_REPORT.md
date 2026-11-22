# D-135 REPORT — OFFICE_BROWSER_E2E (CORS/preflight onarimi)

**Rol:** BUILDER · **Karar:** STANDARD 38/40 (eşik 32) — self-report; bağımsız VERIFIER koşusu YOK
**Ortam:** Windows, PowerShell, Python 3.11.9, node v24.14.0 — tüm koşular cihazda (sandbox yok)

---

## (a) RESUME NOTU

| Alan | Değer |
|---|---|
| Kesinti noktası | RESUME1 oturumu ADIM 0 ölçümünde upstream koptu; hiçbir dosya yazılmamıştı |
| Disk durumu | `git diff -- tools/office_control.py` **boş** → yarım diff YOK |
| BASELINE_SHA (`tools/office_control.py`) | `129B9CD3D007BCC76F8454E3BE6BBC70E424B90042025BC9F0F525F28D2864D1` |
| Durum dalı | **A** — `do_OPTIONS` YOK, `_send` eski (koşullu ACAO, L125/L131) |
| Uygulanan yol | ADIM 1 tam uygulandı (tek-kaynak `_send` + `do_OPTIONS`) |
| İterasyon sayacı | bu tur = **1** (tavan 3; iterasyon 2/3 gerekmedi) |
| `scripts/ofis_doktor.ps1` başlangıçta var mı | VAR (33 satır, untracked) → 45 satıra çıkarıldı |
| `office3d/office3d_console.js` başlangıç satır | 210 → **210 (değişmedi)** |

**Neden A:** preflight hiç yoktu. Tarayıcı `POST /intent` + `X-Office-Token` başlığı için CORS preflight yapar; OPTIONS cevaplanmadığı için fetch network hatası veriyordu. PowerShell testi preflight yapmadığı için bu katman hiç görülmemişti (kök neden doğrulandı).

## (b) Artefaktlar — yol / satır / bayt / SHA256

| Dosya | Satır / limit | Bayt | SHA256 |
|---|---|---|---|
| `tools/office_control.py` | 274 / **280** | 19401 | `99D826161EDEB70F9F9CD3D01CCFFB979E793F9231BF4BB1199DB31B8FE7D755` |
| `scripts/ofis_doktor.ps1` | 45 / — | 3480 | `D61E4CE843B653E55BCC72886435708BE659EE37F489E457B4396CD5BB1B90FD` |
| `scripts/office_control_cors_test.py` | 105 / — | 4416 | `6639DA87FA3845D371FBC121F6F7A3100C2E0A7C511F3ADBDFE7B03A3CEA1BBD` |
| `superagent/03_briefs/D-135_allowlist.json` | 27 / — | 811 | `0F00B58AAD9557BB910A2415A5C85EF617935543684C1D4FAB175FCFBB34E99F` |
| `office3d/office3d_console.js` | 210 / 210 | 11732 | `A862E1FF58C9E5DC228D378B87CAD650BADABF8E144EC8C206597E2AF6B266D3` (**değişmedi**) |

**Değişen bölge (`tools/office_control.py`, yalnız CORS):**
- `_send(code, obj=None, extra=None)` — ACAO + `Vary: Origin` **tek kaynak**; `obj is None` → govde yok + `Content-Type` yok; `extra` başlıkları sonradan eklenir.
- `do_OPTIONS` — `_pre(False)` sonrası `204` + ACAM/ACAH/Max-Age; **ACAO göndermez**.
- Token/auth/`_pre`/intent mantığı: **0 satır değişiklik**.

## (c) Ölçümler

**CORS testi — `python scripts/office_control_cors_test.py` → 7/7 · exit 0**

```
[OK]  H18 preflight -> 204 + ACAO==ORIGIN + ACAM OPTIONS + ACAH x-office-token
[OK]  H19 POST /intent (status, mock) dogru token -> 200 + ACAO
[OK]  H19b GET /intents dogru token -> 200 + ACAO (tarayicinin gercek yolu)
[OK]  H20 yanlis token -> 401 + ACAO
[OK]  H21 izinsiz Origin -> 403
[OK]  H22 her yanitta ACAO baslik SAYISI == 1 (cift baslik kilidi)
[OK]  H23 204 govdesiz + Content-Type YOK
cors_exit=0
```

Not: H19 brief'te `POST /intents` yazıyor; gerçek sözleşmede POST yolu `/intent`, `/intents` GET'tir (office_control.py L148-149). İkisi de ölçüldü (H19 + H19b), sözleşme değiştirilmedi.

**Self-test x2:** `python tools/office_control.py --self-test` → **16/16, exit 0** (koşu 1 = 0, koşu 2 = 0)

**Regresyon 12 modül, exit 0:** office_stream, office_dispatch, office_bridge, office_view, role_gate, compaction_policy, memory_recall, memory, skill_lint, incident_log, independent_audit, fleet → `regression_all=True`

**Diğer:** `python -m py_compile tools/office_control.py` exit 0 · `node --check office3d/office3d_console.js` exit 0 · `ofis_doktor.ps1` PowerShell parser → `PARSE OK`

**Donmuş modüller (koşu öncesi = sonrası, SHA birebir):**

```
office_bridge.py   7AC8A09C0C3616E3B798D7D9BD34EBCF0ABF851FAA7A0A9D5216069A9FAADBAF
office_stream.py   2F691ED907FABD32799174E29CEC544E924689F93F89AA07DEF045EB30183D6D
office_view.py     C05B8C4346AAE1672954384D328B5D70C5EEBF92DECC093D3EEA59906880433A
role_gate.py       6AE6E9E3D7FEF08BCFC13E19EC9232783770FDE9B7AF3B943FE89B9BDDF52293
office_dispatch.py AA67E02E097420D02733152A70976B88448ABD7841C1D33A1ECA47F6B96422D9
office3d.js        0386A90E0DF0ACD3C3C8BCB608D9C73A47873EE9D5A49868590A30B656C1A928 (D-124 ile ayni)
office3d_anim.js   BDF1E16E195C05BA0A86664B3F2A990B56595AA78BA54775F48189FADA4C38D5 (D-124 ile ayni)
office3d_assets.js C4DBCD1F15DB30DF78E1C176D306FF7EA9C04A34288863C6B99EBAC0F819C8EA (D-124 ile ayni)
```

**Doktor ölçüm seti (yeni satırlar):** `preflight(OPTIONS)` + `ACAO` sinyali; yeni verdict dalı `CORS kirik` → çözüm `D-135 patchini uygula/raporla`. Dal sırası: control kapalı → control bozuk → **CORS kirik** → 401 → 403 → pano ezilmiş → sağlam. Mevcut dallar ve `pano==dosya token` karşılaştırması korundu.

## (d) Limit beyanı

`tools/office_control.py` limiti bu karar için **260 → 280** (274 kullanıldı, pay 6). Gerekçe: preflight + tek-kaynak ACAO yüzeyi ~+15 satır; sıkıştırma davranış riski taşır. Limit **`superagent/03_briefs/D-135_allowlist.json`** içinde makine-okunur (`limits`), verifier elle regex yazmaz. `office3d/office3d_console.js` limiti 210, kullanım 210 (değişiklik yok).

## (e) Gaps

- **tarayici_ici_fetch_insan_kapisi:** Gerçek tarayıcı fetch'i bu oturumda koşulmadı. Ölçüm başlık düzeyinde (gerçek HTTP, ephemeral port, gerçek `make_server`); tarayıcının CORS uygulaması ve `KONSOL ONLINE` rozeti **kullanıcı F12 + BAĞLAN** adımıyla doğrulanmalı. Kırmızı kalırsa iterasyon 2.
- **preflight_cache:** `Access-Control-Max-Age: 600` — eski başarısız preflight sonucu tarayıcıda önbellekteyse kullanıcı Ctrl+F5 yapmalı.
- **https_yok:** Yalnız `http://127.0.0.1`; uzak/multi-origin senaryosu kapsam dışı (tek sabit ORIGIN).
- **cors_test_baglanti_disi:** Test `make_server` + mock `run` kullanır; `git`/`powershell` gerçek yolunu koşmaz (kasıtlı: hızlı, tahribatsız).
- **tek_makine:** Token tek makine, tek kullanıcı varsayımı (D-125 gap'i aynen geçerli).

## (f) Beyan

**Commit, verify ve denetim YAPILMADI.** `git commit`/`git add` çalıştırılmadı, `verify.jsonl` yazılmadı, `independent_audit.py` koşulmadı. Paket kurulmadı. `localStorage`/`sessionStorage` kullanılmadı. Token HTTP gövdesinde veya logda servis edilmedi. Donmuş modüllere ve `superagent/**` altına (bu rapor + `D-135_allowlist.json` + `qa_reports/D-135.json` dışında) yazılmadı. `office3d/office3d_console.js` değiştirilmedi.

Diske yazılanlar: `tools/office_control.py` (güncellendi), `scripts/ofis_doktor.ps1` (güncellendi), `scripts/office_control_cors_test.py` (yeni), `superagent/03_briefs/D-135_allowlist.json` (yeni), `superagent/03_briefs/D-135_REPORT.md` (bu dosya), `superagent/04_docs_memory_context/qa_reports/D-135.json` + `office3d/D-135.json` (çift kopya).

**BUILDER durdu.**
