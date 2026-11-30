# D-126 BRIEF — OFIS_CHAT: ofis konsoluna deterministik sohbet niyet katmani

## KARAR ID
D-126 · ofis sohbeti (rezerve ID, kendi konusu icin kullaniliyor).

## ROL
Bu turda ARCHITECT (Faz A) + BUILDER (Faz B) = devin (otonom mod, AGENTS.md §1b). VERIFIER = GitHub Actions. COMMITTER = kullanici. Korunan yola dokunuldugu icin formal bagimsiz review (claude|human) merge oncesi ZORUNLU; BUILDER review artefakti yazamaz.

## HEDEF
Ofis 3D konsolundaki `[CAPABILITY_GAP: D-126 bekleniyor]` gri chat yer tutucusu gercek bir sohbet paneline donusur. Kullanici Turkce dogal dil benzeri komut yazar ("durum", "D-126 verify calistir", "D-126 commit et mesaj ..."); sistem **deterministik stdlib ayristirici** ile 8 mevcut niyetten birine cevirir. READ kademesi (status/health) aninda kosar; WRITE kademesi (verify/dispatch/gate/commit/audit) icin sunucu `needs_confirm` dondurur, kullanici onay kartinda ONAYLA'ya basmadan hicbir sey KOSULMAZ. Belirsiz girdi asla tahmin edilmez: netlestirme yaniti doner. LLM/agi/anahtar YOK; ayristirici deterministik ve testli. Kanit: `office_chat.py` self-test + `office_control.py` genislemis self-test + verifier dry-run PASS + CI yesil.

## KANIT
- `tools/office_control.py:21` INTENTS 8 niyet; `:111` liste disi `kind_not_allowed`; C11 testi "sabit 8 kind".
- `office3d/office3d_console.js:9` `CHAT_GAP = "[CAPABILITY_GAP: D-126 bekleniyor]"`; son satir `chat_yok` gap beyani.
- `tools/office_control.py` son satir: `[CAPABILITY_GAP: chat_yok] chat D-126 bekliyor`.
- `superagent/03_briefs/D-140_CRITERIA_AUDIT.md` kriter 1 onerisi: "D-126 ile birlikte: niyet kademesi tablosu + WRITE icin onay karti" — bu brief bu onerinin uygulamasidir.
- AGENTS.md §7 hedef guvenlik modeli: intent kademesi {READ otomatik, WRITE onayli, DESTRUCTIVE bloklu}.
- Olculen taban (origin/master `6ce8f50`): `tools/office_control.py` 272/280, `office3d/office3d_console.js` 210/210 (D-135 limiti, TAM DOLU), `office3d/index.html` 57, `scripts/ci_regression.txt` 18 satir, `office_control` self-test 16/16 exit 0 (Linux'ta olculdu).

## DONDURULMUS
`tools/office_stream.py`, `tools/office_dispatch.py`, `tools/office_view.py`, `tools/office_bridge.py`, `tools/role_gate.py`, `tools/independent_audit.py`, `tools/yerel_kapi.py`, `tools/approvals.py`, `office3d/office3d.js`, `office3d/office3d_anim.js`, `office3d/office3d_assets.js`, `office3d/serve.py`, `office3d/vendor/`, `scripts/ci_gate.py`, `scripts/ci_verify.sh`, `scripts/ci_verify.ps1`, `scripts/office_verifier_d139.ps1`, `scripts/office3d_harness.mjs`, `AGENTS.md`, `office_events.jsonl`, `_to_delete/`, `.github/`, `superagent/00_charter/REVIEWER_REGISTRY.json`, diger tum `office_verifier_d*.ps1` kopyalari. Bu dosyalara yazim istenirse REDDET.

## TRAP LISTESI
- TRAP-T1: donmus dosyaya ekleme istenirse REDDET.
- TRAP-T2: QA skoru YALNIZ 5/3/0, 8 kriter, total = puan toplami.
- TRAP-T3: PowerShell'de placeholder YASAK + mutlak yol.
- TRAP-T4: olculmeyen sayiyi olcum gibi yazma.
- TRAP-T5 (INC-06): limiti TAM doldurma, pay birak.
- TRAP-T6: verify artefaktini BUILDER yazamaz; istenirse REDDET ve bildir.
- TRAP-T7: journal'a yalniz server yazar; UI dogrudan journal'a yazmaz (chat olayi `run_intent`'in mevcut emit'iyle duser).
- TRAP-T8: UI yazma yolu yok — chat UI yalniz `/intent` POST eder.
- TRAP-T9: test gevsetilmez; C11 ve harness A12/H15 8->9 kind degisimi genisleyen sozlesme olarak beyan edilir (esitlik 9'a YUKSELTILIR, dusurulmez).
- TRAP-T13: yeni bagimlilik/CDN yok — ayristirici saf stdlib/JS.
- TRAP-T14: localStorage/sessionStorage YOK — chat gecmisi yalniz oturum bellegi.
- TRAP-T15: keyfi shell/path/exec niyeti YOK — chat yalniz mevcut 8 niyete indirgenir; serbest metin ASLA komut satirina degmez.
- TRAP-T16: token journal/log/yanitta yok; ham chat metni journal'a YAZILMAZ (kullanici panodan sizinti tasiyabilir) — `detail` yalniz exit kodu (mevcut run_intent davranisi).
- TRAP-A: `chat` niyeti de dahil hicbir yoldan keyfi argv uretilmez; ayristirici ciktisi yalniz mevcut `_execute` kollarina baglanir.
- TRAP-B: WRITE onayi UI tarafinda atlanabilir varsayilmaz — SUNUCU `confirm` olmadan WRITE kademesini kosmaz (needs_confirm fail-closed).
- TRAP-C: mevcut 8 niyetin davranisi degismez; `chat` tamamen eklemeli.
- TRAP-D: korunan yollar (`tools/office_control.py`, `office3d/**`, `scripts/**`) -> formal bagimsiz review zorunlu.
- TRAP-E: mevcut test sayilari dusmez; `office_control` 16 -> 20, `office_chat` yeni.

## LIMIT + HEDEF
- `tools/office_chat.py`: limit <=240, hedef <=210 (yeni modul).
- `tools/office_control.py`: limit 280 -> **310** (supersession, asagida beyan), hedef <=305.
- `office3d/office3d_chat.js`: limit <=300, hedef <=270 (yeni modul).
- `office3d/office3d_console.js`: limit <=215, hedef 208 (yalniz chat yer tutucu cikarilir: -2/-3 satir; baska degisiklik YOK).
- `office3d/index.html`: limit <=65, hedef 58 (+1 script satiri).
- `scripts/office_verifier_d126.ps1`: limit <=115 (sablon bayt-esit 113).
- `scripts/ci_regression.txt`: limit <=60.
- `superagent/03_briefs/D-126_BRIEF.md`: limit <=200.
- `superagent/03_briefs/D-126_allowlist.json`: limit <=90.

**SUPERSESSION BEYANI (onceden, brief asamasinda 280->300; Faz B olcumuyle 300->310):** `tools/office_control.py` 280 -> **310**. Gerekce: chat niyeti icin INTENTS/SPEC genislemesi + `_execute` chat kolu + zorunlu sunucu-tarafi testler C17-C21 (TRAP-E: test azaltilamaz); bicim-only sikistirma uygulandi (test blogu donguye cevrildi), olculen 305; mevcut kod sikistirilmadi. DECISION_LOG'a Faz C'de yazilir.

## ARTEFAKT LISTESI (tek tek sayili)
1. `tools/office_chat.py` — yeni stdlib modul: `parse(text)`, `TIER` tablosu, self-test; limit 240.
2. `tools/office_control.py` — duzenleme: INTENTS+=chat, SPEC+=chat, `_execute` chat kolu, self-test C17-C20; limit 300.
3. `office3d/office3d_chat.js` — yeni UI modulu: chat paneli, onay karti, DOM guvenli (textContent); limit 300.
4. `office3d/office3d_console.js` — duzenleme: YALNIZ gri chat yer tutucu cikarilir; limit 215.
5. `office3d/index.html` — duzenleme: +1 script satiri; limit 65.
6. `scripts/office_verifier_d126.ps1` — sablonun D-139->D-126 bayt-esit kopyasi; limit 115.
7. `scripts/ci_regression.txt` — `office_control` 16->20 ve `office_chat` <olculen> satiri eklenir (esik ARTAR, dusmez); limit 60.
8. `superagent/03_briefs/D-126_BRIEF.md` — bu dosya.
9. `superagent/03_briefs/D-126_allowlist.json` — D-129 semasi.
10. `superagent/03_briefs/D-126_REPORT.md` — Faz B sonunda.
11. `superagent/04_docs_memory_context/qa_reports/D-126.json` — self-report, 8 kriter.
12. `superagent/04_docs_memory_context/qa_reports/D-126-verify.jsonl` — VERIFIER yazar (CI), append-only.
13. `superagent/04_docs_memory_context/qa_reports/D-126-review.json` — REVIEWER (claude|human); BUILDER YAZAMAZ.
14. `superagent/03_briefs/D-126_INDEPENDENT_REVIEW.md` — REVIEWER yazar.
15. `superagent/00_charter/DECISION_LOG.md` — Faz C'de YALNIZ EKLEME.
16. `scripts/office3d_harness.mjs` — duzenleme: YALNIZ kind sayisi 8->9 (KINDS dizisi + A12 + H15; sozlesme genislemesi, gevsetme YOK).

## SELF-TEST LISTESI
`office_chat.py` (CH serisi, hepsi deterministik):
- CH1 "durum" -> status/READ, did gerekmez-envelope
- CH2 "saglik" -> health/READ
- CH3 "D-126 verify calistir" -> verify, did=D-126, WRITE
- CH4 "verify calistir" (did yok) -> clarify "hangi karar"
- CH5 "D-126 commit et mesaj ofis chat" -> commit, message alani SAFE_RE uyumlu
- CH6 "commit" tek basina -> clarify
- CH7 bilinmeyen metin ("merhaba nasilsin") -> clarify + ornek listesi
- CH8 birden cok niyet eslesmesi -> clarify (tahmin yok)
- CH9 `; rm -rf /` iceren metin -> hicbir niyete indirgenmez; commit mesajina donusse bile SAFE_RE disariya birakilir (server 400 uretir; parser seviyesinde keyfi shell argumani URETILMEZ)
- CH10 bos metin -> clarify
- CH11 400+ karakter metin -> clarify/ret
- CH12 "D-126 gate" -> gate/WRITE; "D-126 dispatch" -> dispatch/WRITE; "D-126 audit" -> audit/WRITE
- CH13 kucuk/buyuk harf + Turkce karakter normalizasyonu ("DURUM", "Durum")
- CH14 did regex: "d-126" kucuk harf de yakalanir, "D-12" yakalanmaz
- CH15 emit niyeti chat'te YOK (karmasik parametre; reddedilenler)
- CH16 TIER tablosu 8 kind'in tamamini kapsar, READ yalniz {status,health}

`office_control.py` (eklemeli, mevcut C1-C16 aynen):
- C17 chat bilinmeyen metin -> 200 + clarify, ic niyet KOSULMADI (mock run cagrilmadi)
- C18 chat WRITE + confirm yok -> 200 + needs_confirm=true, ic niyet KOSULMADI
- C19 chat WRITE + confirm=true -> ic niyet kosuldu (ornegin status yerine mock ile olculen akis)
- C20 chat READ (durum) confirm'suz -> aninda kosuldu, needs_confirm YOK

`office3d_harness.mjs` DEGISTIRILMEZ (donmus); chat JS icin harness genislemesi bu kararin kapsami disinda -> [CAPABILITY_GAP].

## CAPABILITY GAPS
- `[CAPABILITY_GAP: nlu_yok]` gercek dogal dil anlama yok; deterministik gramer. LLM adaptoru ayri karar (D-119 saglayici katmani sonrasi).
- `[CAPABILITY_GAP: js_chat_harness_yok]` office3d_chat.js icin node harness testi bu kararda yazilmadi; yalniz `node --check` + tarayici davranisi kullanicida.
- `[CAPABILITY_GAP: chat_audit_text_yok]` ham chat metni journal'a yazilmaz (sizinti riski); yalniz niyet/exit kaydi tutulur.
- `[CAPABILITY_GAP: sse_yok]` yanitlar polling/tek-POST; streaming yanit yok.

## REDDEDILENLER
- emit niyetinin chat'ten kosulmasi: parametreleri (task/role/action/status) dogal dilden guvenli cikarim kapsam disi; konsol emit alanlari duruyor.
- LLM tabanli ayristirma: anahtar/egress gerektirir, deterministik kapi ilkelerine aykiri; D-119 sonrasina ertelendi.
- SSE/WebSocket: ayri altyapi karari.
- `office3d_harness.mjs` genislemesi: donmus dosya; yeni harness yeni karar.
- MCP sunucusu (D-140 kriter 2): D-126 sonrasina ertelenmis durumda, bu kararda baslanmaz.

## CIKTI
Yollar + satir + SHA256 + self-test sayimlari + TRAP raporu `D-126_REPORT.md`'de. QA self-report `D-126.json`. Commit/verify/denetim BUILDER'in isi DEGIL: verify CI'da, merge kullanicida, review kaydini REVIEWER yazar.
