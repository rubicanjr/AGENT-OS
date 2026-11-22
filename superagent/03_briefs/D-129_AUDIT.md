# D-129 AUDIT — OFFICE_CONTROL_PLANE guvenlik/veri-akisi denetimi

ROL: ANALYST (read-only). Bu belge tek izinli yazma; kod/commit degisikligi YAPILMADI.
Kapsam: `tools/office_control.py`, `tools/office_dispatch.py`, `tools/role_gate.py`,
`tools/office_bridge.py`, `tools/office_stream.py`, `tools/office_view.py`,
`office3d/office3d_console.js`, `scripts/ofis_doktor.ps1`, `superagent/03_briefs/D-135_allowlist.json`.
Yontem: dosyalar yeniden okundu; satirlar `Select-String`/`grep` ile dogrulandi (tahmin yok).

Risk: YUKSEK / ORTA / DUSUK. Bulgular "kanit — dosya:satir" biciminde.

---

## 1) Intent -> girdi -> fonksiyon/subprocess -> yazilan dosya/yol

Giris noktasi: `office_control.py` HTTP `POST /intent` (155-163) -> `run_intent` (104-111) ->
`_execute` (86-96) -> `_argv` (58-67) -> `_sh` (44-49). Tek yetki kapisi: `_pre` (142-147)
(token + Origin). `decision_id` butun intent'lerde `DID_RE` ile dogrulanir (14, 108).

| intent | HTTP girdi alanlari | fonksiyon | calisan komut (argv listesi) | yazan yol |
|---|---|---|---|---|
| status | decision_id | `_argv` (60) -> `_sh` | `python office_stream.py --show` | YAZMAZ (salt-okur, print) |
| health | decision_id | `_execute` (87-90) | `urlreq.urlopen(HEALTH_URL)` (89) | YAZMAZ |
| emit | decision_id, task_id, role, action, status, detail | `_bad_emit` (68-73) + `_argv` (67) | `python office_stream.py --emit <did> <task> <role> <action> <status> <detail>` | `stream_path()` = `office_events.jsonl` (stream 24, 63) |
| verify | decision_id | `_argv` (61) | `powershell -ExecutionPolicy Bypass -File scripts/office_verifier_dNNN.ps1` | dogrudan yok; verifier script'i ne yazarsa |
| dispatch | decision_id | `_argv` (62) | `python office_dispatch.py --decision <did>` | journal + DECISION_LOG + git commit + audit (asagi) |
| gate | decision_id | `_argv` (63) | `python role_gate.py --check <did> commit COMMITTER rubi-committer` | YAZMAZ (salt-okur verdict) |
| commit | decision_id, message | `_commit` (74-85) | once gate (77), sonra `git add -A`, `git commit -m "<did>: <msg>"`, `git log -1` (81) | calisma agaci + git object DB |
| audit | decision_id, module? | `_argv` (64-66) | `python independent_audit.py --decision <did> --module <m> --limit <m>=<n>` | YAZMAZ (denetim raporu stdout) |

Her intent sonunda `stream.emit(did, "CTRL", "SYSTEM", "intent_<kind>", ...)` yazilir (111) ->
journal'a bir satir eklenir. Yani status/health/gate/audit gibi "salt-okur" niyetler bile journal'a yazar.

`dispatch` alt-zinciri (`office_dispatch.py:40-64`): verifier script (51) -> interlock `role_gate.check`
(53-55) -> `ensure_log` DECISION_LOG append (36) -> `git add -A`/`git commit` (57) ->
`independent_audit.py` (60). `ensure_log` idempotent skip (31-35).

`role_gate` tek yazma yolu: `write_verify` (43-49) -> `<QA>/<did>-verify.jsonl` append (48).
`office_bridge` HIC yazmaz: tum route'lar `payload()` (20-31) salt-okur; `open` yalniz okuma (17).

Not: `office_view.py` da salt-okurdur; tek istisna kapanista `viewer_closed` olayi (73-76, 79 yorum).

---

## 2) subprocess / shell kullanimi

Olcum: denetlenen 6 Python dosyasinda `shell=True`, `os.system`, `os.popen`, `eval(`, `exec(`,
`Popen` YOK (grep temiz). Tum cagrilar argv listesi + `subprocess.run(capture_output, text, timeout)`.

Kanit / satirlar:
- `office_control.py:35` — `subprocess.run(["clip.exe"], input=t, ...)` (sabit executable, argv yok).
- `office_control.py:46` — `subprocess.run(argv, ..., timeout, cwd=cwd or ROOT)`; `argv` listesi `_argv` (58-67)'den.
- `office_control.py:81` — git komutlari sabit liste: `["git","add","-A"]`, `["git","commit","-m","%s: %s" % (did,msg)]`, `["git","log","-1","--oneline"]`.
- `office_dispatch.py:21` — `subprocess.run(cmd, ..., timeout=t)`; `cmd` listesi.
- `office_dispatch.py:57` — `["git","add","-A"]`, `["git","commit","-m", did + ": office dispatch"]`.
- `office_view.py:160,184` — yalniz self-test icinde `subprocess.run([sys.executable, "-c"/script ...])`, girdi ic kod.

Kullanici metni komuta giriyor mu?
- `decision_id`: HTTP'de `DID_RE` (office_control 14, 108) ile `^D-[0-9]{3}$`; `_argv` icine giren tek kullanici alani. Enjeksiyon yuzeyi yok (bosluk/`;`/quote imkansiz).
- `message` (commit): `SAFE_RE` (16, 76) `^[A-Za-z0-9 .,:_\-/()\[\]]{1,200}$`; `; | & $ ` > < " ' \n` REDDEDILIR. C18 testi bunu dogruluyor (218-219).
- `detail` (emit): `SAFE_RE` (73).
- `task_id` / `action`: `TASK_RE` (14) / `ACT_RE` (15) ile kisitli; `role`/`status` sabit enum (17, 70-72).
- `module` (audit): `AUDIT` dict anahtarinda olmali (92); aksi 400.
- `--port` CLI: `int(...)` (258) — TypeError'da yakalanmaz (DoS, yerel CLI).

Risk: YUKSEK bulgu YOK. Enjeksiyon yuzeyi argv-liste + regex allowlist ile kapali.
ORTA: `verify` yolu string formatlama ile kuruluyor (61) — `did` regex'ten gectigi icin guvenli, ama
kod savunmasi tek katman (regex kaldirilirsa `..` aciga cikar). Savunma derinligi icin `_argv` icinde de
`DID_RE` dogrulamasi onerilir (su an yalniz `run_intent` 108'de var).
DUSUK: `open(lg2,"w")` / `open(scr,"w")` yalniz self-test sabit temp yollari (dispatch 93,126) — uretim yolu degil.

---

## 3) Yol yazma yetkisi / repo disi yazma / path traversal

Yazma noktalari (uretim):
- `office_stream.append` -> `stream_path()` (stream 55-65). `stream_path()` ENV override:
  `AGENT_OS_OFFICE_STREAM` (stream 8, 24). Env **islem ortamina** ait; HTTP'den set edilemez.
  Ancak env'e yazabilen bir surec journal'i **herhangi bir dosya yoluna** yonlendirebilir; `append`
  (63) hedef dizin varligini/kontrollunu dogrulamaz. Risk: ORTA (yerel, env guveni).
- `office_control._persist` -> `token_path()` (97-103, 31-32). Varsayilan `%LOCALAPPDATA%\agent_os\control.token`;
  `AGENT_OS_TOKEN_DIR` env ile degistirilebilir (18, 31). Repo koku disinda (C16 testi, 240). `chmod(0o600)`
  (101) Windows'ta pratikte no-op -> DOSYA ACL'ine guvenilir. Risk: ORTA.
- `office_dispatch.ensure_log` -> `DECISION_LOG.md` append (12, 31-38). Sabit repo yolu.
- `office_dispatch` git add -A (57) -> **calisma agacindaki TUM degisiklikleri** stage eder (kapsam genis);
  commit sonrasi `independent_audit` (60). Risk: ORTA (istemeden baska dosya commit'lenebilir).
- `role_gate.write_verify` -> `verify_path(did)` (27, 48): `os.path.join(qa, "%s-verify.jsonl" % did)`.
  `did` **burada dogrulanmaz**. HTTP yolunda `run_intent` regex'i korur (108), ama:
  `role_gate.py` CLI `--check <did>` (159-160) ve `office_dispatch.run_dispatch(did)` (55) `did`'i
  dogrulamadan `verify_path`/`verifier_script`'e gecirir.
  - `office_dispatch.verifier_script` (16): `did.replace("-","").lower()` sonrasi `..` ve `/` KORUNUR ->
    `--decision ../../x` ile `scripts/` disina cikilabilir (dosya **okuma**; script varsa powershell calisir).
  - `role_gate.verify_path` (27): `../` iceren `did` QA dizini disina **yazabilir** (`write_verify` yalniz
    verifier rolu + `--emit-verify` CLI ile cagrilir; HTTP'den `did` regex'li).
  Risk: ORTA (yerel CLI ile tetiklenebilir traversal; HTTP'den kapali).

Path traversal kontrolu: HTTP sinirinda VAR (DID_RE); kutuphane/CLI sinirinda YOK.
Repo disi yazma: token dosyasi bilincli olarak repo disinda (tasarim); journal ENV ile repo disina cikabilir.
Symlink/TOCTOU kontrolu hicbir yazma noktasinda yok (journal append, token write, verify append).

---

## 4) Egress (dis ag) ve allowlist

Dis ag cagrisi: **YOK**. Olculen tum ag erisimi loopback.
- `office_control.py:12` — `HOST="127.0.0.1"`, PORT 8767; `make_server` bind bu adrese (175).
- `office_control.py:13,89` — tek cikis `urlreq.urlopen(HEALTH_URL)` = `http://127.0.0.1:8765/health`.
- `office_control.py:177` — `http.client.HTTPConnection(HOST, port)` (yalniz self-test `_req`).
- `office_bridge.py:10` — `HOST="127.0.0.1"`, port 8765; bind (75). Cikis cagrisi yalniz self-test `_probe` (86).
- `office3d_console.js:8` — `CTL=127.0.0.1:8767`, `BRIDGE=127.0.0.1:8765`; `fetch` yalniz bu iki taban (87,128,148,195-196).
- `scripts/ofis_doktor.ps1:14,19,25` — `Invoke-WebRequest` yalniz `127.0.0.1:8767`.
Egress allowlist mekanizmasi: kodda genel bir URL allowlist YOK; bunun yerine sabit `HOST/PORT/ORIGIN`
sabitleri ve sabit `INTENTS`/`AUDIT` allowlist'leri var. Yeni bir URL eklemek kod degisikligi gerektirir.
Risk: DUSUK.

CORS / Origin:
- `office_control.py:143-144` — `Origin` header VARSA `ORIGIN` (`http://127.0.0.1:8899`) ile **tam esitlik**
  yoksa 403. Wildcard yok.
- Ancak `Origin` header YOKSA kontrol atlanir (143 `if o is not None`): tarayici disi istemci (curl/script)
  Origin gondermeden gecebilir — token hala zorunlu (145).
- `_send` (125-141) tek kaynak: her yanitta `Access-Control-Allow-Origin: ORIGIN` (129) + `Vary: Origin` (130);
  401/403/204 dahil. `do_OPTIONS` (164-170) token istemez, 204 + Methods/Headers/Max-Age doner.
- `office_bridge.py:56` — `Access-Control-Allow-Origin: *` (salt-okur veri; beyanli, 150). Bu wildcard
  konsolun `/waiting`+`/board` okumasini saglar; bridge'de auth yok.
Risk: ORTA — konsolun okuma kanali (8765) wildcard + auth'suz; yazma kanali (8767) token'li.

DNS/redirect: `urlopen` yalniz sabit loopback URL; redirect takibi teorik olarak var ama hedef sabit.

---

## 5) Token sizinti yuzeyleri

Token uretimi/saklama: `office_control.py:257` `secrets.token_urlsafe(24)`; oturum bellegi `TOKEN` (11).

| # | Yuzey | Kanit | Degerlendirme |
|---|---|---|---|
| T1 | Duz metin dosya (repo disi) | `_persist` 97-103; `token_path` 32 | ORTA — diskte duz token; chmod 600 (101) Windows'ta etkisiz; ACL'e bagli |
| T2 | Pano (clipboard) | `_clip` 35; `main` 260-261; `show_token` 43 | ORTA — herkes okuyabilir; `ofis_doktor.ps1:11` panoyu okur |
| T3 | stdout (server banner) | `main` 263 `"X-Office-Token: %s"` | ORTA — terminal/konsol gecmisi/log yakalama sizdirir |
| T4 | `--show-token` cikti | `show_token` 37-43 | DUSUK — ekranda MASKELI, tam token yalniz panoya |
| T5 | HTTP yanit govdesi | `_tail` 51 token replace; hata govdeleri sabit (106,108,144-146) | DUSUK — yanitlarda token redakte |
| T6 | HTTP istek header | JS `authHeaders` 92,130,148; `_req` 178 | DUSUK — loopback duz HTTP; yerel sniffer riski |
| T7 | Log/journal | `Handler.log_message` no-op 116; bridge `log_message` 39; journal `detail` = intent adi/exit 111 | DUSUK — token journal'a yazilmaz; `detail` sabit |
| T8 | JS DOM | `office3d_console.js:46` password input `ctlToken`; `:11` JS degiskeni | ORTA — DOM'da okunabilir (devtools/extension); kalici depolama YOK (208-210 beyan) |
| T9 | Sekme URL/gecmis | console sabit URL'ler (8); token URL'e konmaz | DUSUK |
| T10 | ofis_doktor.ps1 | 8,17 dosyadan token okur, 19 header'a koyar; ekrana token YAZMAZ (yalniz `pano==dosya token` boolean 21) | DUSUK |
| T11 | Surec komut satiri | token argv'de degil; `--show-token` argv'siz | DUSUK |
| T12 | Hata mesaji | `ERR` 10 token degeri icermez, yalniz komut onerir | DUSUK |

Ek: `_tail` redaksiyonu yalniz `TOKEN` **global** dolu ise calisir (51); token bosken (ornegin alt surecte
TOKEN set edilmeden) redaksiyon yok — pratikte token bosken sizacak deger de yok.
`stream.emit` `detail` alani ham `str(ex)` (111) — token icermez ama ileride serbest metin eklenirse PII/cred scrub yok (stream 215 gap).

---

## 6) Mevcut testlerin KAPSAMADIGI guvenlik senaryolari

Mevcut test seti: office_control C1-C16 (185-250), office_stream O1-O14 (148-196), bridge B1-B12 (96-129),
role_gate R1-R14 (115-149), view V1-V12 (141-190), dispatch D1-D12 (90-140).

1. **Path traversal (kutuphane/CLI siniri)** — `role_gate.verify_path` (27) ve `office_dispatch.verifier_script`
   (16) `did="../.."` iceren degerle test edilmiyor. R1-R14 yalniz sabit `D-116`; D1-D12 sabit `D-116/D-117`.
2. **CORS preflight pozitif + tek-kaynak baslik** — C10 (213-214) yalniz yanlis Origin 403'u olcuyor.
   `OPTIONS` 204, `ACAO==ORIGIN`, `Vary: Origin`, **cift ACAO basligi olmamasi** ve Origin'siz istek testi yok.
3. **Journal ENV override / repo disi yazma** — `AGENT_OS_OFFICE_STREAM` (stream 8,24) keyfi yola
   yonlendirilip disari yazma/symlink hedef test edilmiyor.
4. **Token dizini override + dosya izinleri** — `AGENT_OS_TOKEN_DIR` (18,31) ile repo icine yonlendirme ve
   `chmod 600` etkinligi (101, Windows no-op) test edilmiyor; C16 yalniz varsayilan konumu kontrol ediyor.
5. **Token sizinti yuzeyleri** — stdout banner (263), pano (`_clip` 35), `--show-token` panoya tam token
   yazmasi (43) icin "token cikti/panoda gorunmemeli" testi yok (C13 yalniz HTTP govdesi+journal).
6. **Origin'siz (non-browser) istek** — `_pre` 143 `o is not None` nedeniyle Origin yoksa gecisin kabul
   edilmesi, token'siz Origin'siz `/intents` (401 beklenir) senaryosu olculmuyor.
7. **Yazma yarisi / coklu yazar** — `office_stream.last_seq`+`append` (46-65) atomik degil; iki paralel
   `--emit` seq atlatma/bozuk satir testi yok (stream 213 gap beyanli ama test yok).
8. **oversize/negatif/chunked govde** — `Content-Length` (158-160) `n<=0 || n>MAXBODY` testi var (dolayli),
   ama `Transfer-Encoding: chunked`, negatif deger, cift `Content-Length`, non-dict body (163) icin test yok.
9. **`git add -A` kapsam genisligi** — dispatch 57 repoda ilgisiz degisiklik varken hepsini stage eder;
   "yalniz beklenen dosya commit'lendi" testi yok (D11 yalniz commit sayisini olcuyor, 130-133).
10. **`audit` module allowlist atlatma** — 92 yalniz tam-esit kontrol; `AUDIT` anahtarina `..\`/buyuk-kucuk
    harf/`./` varyanti (66 format string) test edilmiyor.
11. **Bridge wildcard CORS + auth'suz yazma denemesi** — B10 (123) ACAO `*` varligini dogruluyor ama
    "uzak Origin bridge'i okuyabilir" ve POST/405 disinda govde sizintisi senaryosu yok.
12. **`_tail`/journal token redaksiyonu** — TOKEN bos/dolu iken kismi token, coklu satir, 40 satir kirpma
    sonrasi redaksiyon testi yok (51).

---

## Ozet (oncelik)

- YUKSEK: yok.
- ORTA: (a) `git add -A` genis stage (dispatch 57); (b) token duz metin dosya+stdout+pano (T1-T3);
  (c) CLI sinirinda path traversal (`role_gate:27`, `dispatch:16`); (d) journal ENV override (stream 24);
  (e) bridge `ACAO:*` + auth'suz okuma (bridge 56).
- DUSUK: CORS Origin'siz gecis (143), Windows chmod no-op (101), argv savunmasinin tek katman olmasi (61).

Not: `D-135_allowlist.json` limitleri — `tools/office_control.py` 274 satir (< 280 limit), 
`office3d/office3d_console.js` 210 satir (= 210 limit). Bu denetimde limit ihlali yok; degisiklik yapilmadi.

---

## Dogrulama (ADIM 2)

Asagidaki blok olcum sonrasi dolduruldu.

- Yol: `C:\Users\rubic\OneDrive\Masaüstü\RUBI OS\QWENPROJELER\AGENT OS\superagent\03_briefs\D-129_AUDIT.md`
- Olcum (bu istatistik blogu eklenmeden onceki icerik): satir 213, bayt 14956,
  SHA256 `A7610B2E977EC8339DE599F697295285DD53FF81852B3D5CC8D363134B0B3AF3`.
- Not: SHA256 kendini icine gomemez (self-reference); nihai dosya hash'i denetim kosusu ciktisinda raporlanir.
- `git status --porcelain`: yalniz iki untracked —
  `?? superagent/03_briefs/D-129_AUDIT.md` (bu rapor, beklenen yeni dosya) ve
  `?? superagent/03_briefs/PROCESS_RULES.md` (ADIM 0'dan beri mevcut beklenen untracked).
- Baska degisiklik YOK. Commit YAPILMADI. Calisma agaci onceki durumla ayni (yalniz bu rapor eklendi).


