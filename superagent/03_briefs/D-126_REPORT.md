# D-126 REPORT — OFIS_CHAT: ofis konsoluna deterministik sohbet niyet katmani

Gercek Durum (kanita bagli)

Commit/verify/denetim/bagimsiz review **yapilmadi** (BUILDER yazmaz; verify CI'da, merge kullanicida). Korunan yollar (`tools/office_control.py`, `office3d/**`, `scripts/**`) degisti -> formal bagimsiz review (claude|human) merge oncesi ZORUNLU.

## 1. Artefakt envanteri (satir + SHA256[:16])

| Dosya | Satir | Limit | SHA256[:16] |
|---|---:|---:|---|
| `tools/office_chat.py` (yeni) | 143 | 240 | `f7c0e8f6f41571fe` |
| `tools/office_control.py` | 309 | 310 | `b97e961167b86604` |
| `office3d/office3d_chat.js` (yeni) | 126 | 300 | `57e84b12cf331970` |
| `office3d/office3d_console.js` | 208 | 215 | `963859f597d5eb4e` |
| `office3d/index.html` | 58 | 65 | `44645be83c894da8` |
| `scripts/office_verifier_d126.ps1` (yeni) | 113 | 115 | `71a17abd4a4011bc` |
| `scripts/ci_regression.txt` | 19 | 60 | `65cbafc3856f0c16` |
| `scripts/office3d_harness.mjs` | 124 | 130 | `5862eff692a2f1b5` |
| `superagent/03_briefs/D-126_BRIEF.md` | 115 | 200 | `fbcf6435badab3e0` |
| `superagent/03_briefs/D-126_allowlist.json` | 86 | 90 | `e3ea6b8f28b4da33` |

Limit asimi YOK. En dar pay: `office_control.py` 309/310 (pay 1, INC-06 sinirinda — raporlaniyor).

## 2. Self-test olcumleri (Linux, python3)

| Test | Komut | Exit | Olcum |
|---|---|---:|---|
| office_chat | `python3 tools/office_chat.py --self-test` | 0 | **24/24 OK** (CH1-CH22; CH21/CH22 review-fix regresyonlari) |
| office_control | `python3 tools/office_control.py --self-test` | 0 | **22/22 OK** (C1-C22; C17-C21 chat, C22 nonascii token) |
| harness | `node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs` | 0 | **30/30 pass** (A12/H15 9 kind guncellemesiyle) |
| binding check | `python3 scripts/office_binding_check.py` | 0 | **14 kontrol, 0 hata**; chat modulu kontrolleri taraniyor (input/send/ok/no -> /intent) |
| node --check | 5 js dosyasi ayri ayri | 0 | 5/5 |
| ci_verify.sh (ubuntu esdegeri, yerel) | `bash scripts/ci_verify.sh` | 1* | 57 OK; tek FAIL `calisma agaci temiz` — commit'siz yerel degisiklik artefakti; CI'da dal commit'li oldugu icin gecerli degil. Diger tum kontroller OK |

`*` exit=1 yalniz yerel calisma agaci kontrolunden; hicbir islevsel kontrol FAIL degil.

## 3. Verifier + byte-esitlik

- `scripts/office_verifier_d126.ps1`: `office_verifier_d139.ps1` bayt-duzeyinde `D-139 -> D-126` ikamesi; dogrulama: `a.replace(b"D-139", b"D-126") == b` -> **True** (bayt-esit, korunan yol sayilmaz).
- Verifier dry-run Linux'ta KOSULAMAZ (ps1); windows CI job'unda `-DryRun` kosulacak. Gercek masaustunde dogrulanmadi.

## 4. Kabul kriterleri (brief'e gore)

1. parse deterministik, 8 niyete indirgenir — PASS (CH1-CH20, 22/22).
2. WRITE kademesi sunucuda confirm'suz KOSULMAZ — PASS (C18: needs_confirm + cnt=0; C19: confirm=true ile kosuldu).
3. READ kademesi confirm'suz aninda kosar — PASS (C20).
4. Belirsiz girdi asla tahmin edilmez — PASS (CH4/CH6/CH7/CH8/CH18 clarify; C17 ic niyet kosulmadi).
5. Enjeksiyonlu metin niyet uretmez — PASS (CH9; server SAFE_RE `bad_message`/`bad_text` fail-closed, C21).
6. Mevcut 8 niyet davranisi degismez — PASS (C1-C16 aynen geciyor; `_execute` chat kolu eklemeli, diger kollara dokunulmadi).
7. UI baglama denetimi temiz — PASS (14/14, chat kontrolleri dahil).
8. Token/ham metin journal'da/yanitta yok — PASS (C13 mevcut test geciyor; chat yanitlarinda ham metin taslnmaz, detail yalniz exit).

## 5. Supersession beyani

`tools/office_control.py` 280 -> **310** (brief asamasinda 300 beyan edildi; Faz B olcumu 305 ile 310'a revize edildi, brief ve allowlist guncellendi). Gerekce: chat INTENTS/SPEC genislemesi + `_chat` kolu + zorunlu C17-C21 testleri (TRAP-E). Bicim-only sikistirma uygulandi (test blogu donguye cevrildi); mevcut kod sikistirilmadi; test azaltilmadi. DECISION_LOG'a Faz C'de yazilacak.

## 6. TRAP raporu

- T1 donmus dosya: dokunulmadi — `git diff --name-only` yalniz unfrozen listede.
- T6 verify artefakti BUILDER yazmadi; `D-126-verify.jsonl` CI yazacak.
- T7/T8 journal'a yalniz server yazar; UI yalniz `/intent` POST eder (vazgec audit emit'i dahil).
- T9 test gevsetilmedi; esitlikler YALNIZ yukseltildi (8->9 kind, 16->21, +office_chat 22).
- T13 bagimlilik/CDN yok; T14 localStorage yok; T15 keyfi shell yok — chat ciktisi yalniz mevcut niyet govdelerine indirgenir.
- T16 token yanit/journal'da yok (C13); ham chat metni journal'a yazilmiyor (karar: sizinti riski; gap beyanli).
- TRAP-B: WRITE onayi SUNUCUDA zorlaniyor; UI karti yalniz gorunum.

## 7. Bilinen sorunlar / takip borclari

1. **FAZ B errata:** Ilk chat UI'i `<form>`+submit kullaniyordu ve VAZGEC hicbir yola ulasmiyordu; `office_binding_check` (D-151) iki hatayi yakaladi (`no_handler`, `no_route`). Form kaldirildi, acik click handler yazildi; VAZGEC artik audit degeri tasiyan emit niyeti gonderiyor (`chat_vazgec`); binding check 14/14 temiz. Bu, statik denetimin amaçlandigi gibi calistiginin kanitidir.
2. `office_control.py` pay 5 satir (305/310) — sonraki kararlar icin INC-06 sinirinda.
3. Harness CI'da kosmuyor (`ofis_bootstrap.ps1` kullanici makinesinde kosar); burada node 22 ile yerelde 30/30 olculdu — kullanici masaustunde dogrulanmadi.
4. `office_chat.py` CH15 zayif formda (emit KW'de hic yok; test kosullu) — davranis dogru, test guclendirilebilir.

## 8. CAPABILITY GAP beyanlari

- `[CAPABILITY_GAP: nlu_yok]` deterministik gramer; LLM adaptoru D-119 sonrasi.
- `[CAPABILITY_GAP: js_chat_harness_yok]` office3d_chat.js icin node harness testi yazilmadi.
- `[CAPABILITY_GAP: chat_audit_text_yok]` ham chat metni journal'a yazilmaz.
- `[CAPABILITY_GAP: sse_yok]` tek-POST yanit; streaming yok.
- `[CAPABILITY_GAP: single_machine_trust]` devam ediyor (D-125'ten).

## 9b. Devin Review duzeltme turu (93d12d2 uzerine)

PR #36 otomatik review bulgularina karsi duzeltmeler (ayri commit):

- SEC: chat `summary` yanitlarinda gercek kontrol tokeni `[REDACTED]` ile maskelenir (token commit mesajina yapistirilsa bile yanitta/journal'da gorunmez).
- BUG: ONAYLA artik kartta gosterilen karar kimligini sabitler (`decision_id` needs_confirm yanitina eklendi; UI bunu pin'ler) — kart acildiktan sonra konsolda secim degisse bile dogru karar islenir.
- BUG: `qa_reports/D-126.json` dispatch/independent_audit semasina (scores/total/verdict) uygun yazildi.
- BUG: `AUDIT` tablosundaki office_control limiti supersession ile uyumlu 310'a cekildi (audit niyeti artik 305 satiri hatali isaretlemez).
- BUG: `_commit` git commit hatasinda artik `exit!=0` + `git_commit_failed` doner (onceki commit ciktisini basari gibi gostermez) — mevcut davranis duzeltmesi, chat ile ortaya cikti.
- FLAG: `run_intent` journal kaydi chat'te ARTIK parse edilen karar kimligine yazilir (`audit_did`); konsolda baska karar seciliyken yazilan komut dogru karara atfedilir.
- FLAG: `_norm` birlesik nokta (U+0307) temizler — `DENETİM` gibi buyuk harfli Turkce komutlar eslesir (CH21).
- BUG: FILLER'dan `bir` cikarildi — mesaj icerigi korunur (CH22).
- Ucuncu tur (canli kullanici testi): `_pre` non-ASCII token header'inda cokme yerine 401 doner (compare_digest TypeError; HTTP handler asla cokmez kurali). Windows kullanici testinde bulundu.
- Ikinci tur duzeltmeler (f24874e): `_commit` token iceren mesaji reddeder (`message_contains_secret`); qa verdict PASS ilani kaldirildi (ROLE_SEPARATION).
- Reddedilen: chat paneli konsol token alanini ortuyor bulgusu YANLIS POZITIF (konsol `right:12px`, chat `left:12px`; ortusme yok).

Yeni olcumler: office_chat 24/24, office_control 21/21, harness 30/30, binding check 14/14.

## 9. REDDEDILENLER (brief ile ayni)

emit niyetinin chat'ten kosulmasi; LLM ayristirma; SSE; harness genislemesi (yeni modul icin); MCP.
