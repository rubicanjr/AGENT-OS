# FINDINGS_REGISTER — acik bulgu defteri

Bu dosya, AGENT OS'ta **tespit edilmis ama kapanmamis** her bulgunun tek
kaydidir. Amaci: bir denetimin bulgularinin PDF'te ya da sohbette kalip
kaybolmasini onlemek.

**Kural:** Bir bulgu ancak (a) kodda artik mevcut olmadigi **olculdugunde** ve
(b) kapatan karar ID'si yazildiginda KAPALI olur. "Muhtemelen duzeldi" KAPALI
degildir.

| Alan | Deger |
|---|---|
| Son olcum | 2026-11-24, master `75ef3a8` |
| Olcum yontemi | Her bulgunun atif verdigi kod parcasi master agacinda aranir |
| Toplam kayitli | 23 (dis denetim) + 11 (ic review) = 34 |
| **ACIK** | **31** |
| KAPALI | 3 |

---

## 1. Dis denetim — ChatGPT/GPT-6.2 Astra, 2026-11-23

Kaynak: "AGENT-OS bagimsiz guvenlik denetimi" raporu. 14 YUKSEK + 5 ORTA + 4 DUSUK.

### YUKSEK (14) — 3 kapali, 11 acik

| ID | Yer (olculdu, `75ef3a8`) | Ozet | Durum |
|---|---|---|---|
| Y-1 | `scripts/ci_gate.py:386` | Kod iceren kararda verify satirinin varligi sart degil; kayit eklendiyse PASS disi karar da hatasiz donuyor | **ACIK** |
| Y-2 | `scripts/ci_gate.py:414` | Kapanmis kararin raporu sonradan kisalirsa rapor-kayit cifti yeniden karsilastirilmiyor | **ACIK** |
| Y-3 | `.github/workflows/verify.yml:98` | check-runs **farkli kosulardan** birlestirilebiliyor; gate kirmiziyken ad sayisi uc olabilir | **ACIK** |
| Y-4 | `tools/agent_loop.py` | Onay kapisi kara liste; ABORTED ve taninmayan durum yurutucuye dusuyor | **KAPALI — D-168** |
| Y-5 | `tools/approvals.py` | Oturum onbellegi test onkosulundan once; kirmizi testte PASS | **KAPALI — D-168** |
| Y-6 | `tools/approvals.py` | Test izi mesaj rolu dogrulanmadan okunuyor; sahte iz kapiyi aciyor | **KAPALI — D-168** |
| Y-7 | `tools/office_dispatch.py:71` | Denetciye yalniz karar numarasi veriliyor; bos modul listesiyle PASS | **ACIK** |
| Y-8 | `tools/role_gate.py:39` | `checks` liste ise bos olmasi reddedilmiyor; olcumsuz PASS mumkun | **ACIK** |
| Y-9 | `tools/office_dispatch.py:68` | Onceden stage edilmis dosyalar ofis commit'ine dahil olabiliyor | **ACIK** |
| Y-10 | `scripts/ofis_servis.py:159` | pidfd yoksa PID yeniden kullanimi; yanlis surece SIGTERM | **ACIK** |
| Y-11 | `tools/office_control.py:107` | **Token ACL daraltmasi basarisizsa uyarip devam ediyor**; token baska hesaba okunabilir kalabilir | **ACIK** |
| Y-12 | `tools/independent_audit.py:85` | Sekiz kriter de 0 ve toplam 0 ise K7 PASS; 32/40 esigi olculmuyor | **ACIK** |
| Y-13 | `scripts/ci_gate.py:211` | Yeni karar kendi allowlist'ini genisletirse bagimsiz karsilastirma yok | **ACIK** |
| Y-14 | `scripts/ci_gate.py:372` | DECISION_LOG kapanisi **ham metin eslesmesi**; alinti da yeterli, tekillik sayilmiyor | **ACIK** |

### ORTA (5) — hepsi acik

| ID | Yer | Ozet | Durum |
|---|---|---|---|
| GPT-O-1 | `tools/office_control.py:89` | Commit hook reddetse bile exit 0 ve eski commit ozeti donuyor | **ACIK** |
| GPT-O-2 | `tools/eval_contract.py:53` | `oracle_match=false` tek satirda medyan 1.0, hata sayaci 0 | **ACIK** |
| GPT-O-3 | `tools/fleet.py:170` | worktree remove reddedilse de `ok=true, removed` donuyor | **ACIK** |
| GPT-O-4 | `tools/pofy_state_server.py:53` | Ikinci gorev bildirimi birinciyi durumdan cikariyor | **ACIK** |
| GPT-O-5 | `tools/office_control.py:42` | Pano aktarimi basarisizken show_token basari bildirip 0 donuyor | **ACIK** |

### DUSUK (4) — hepsi acik

| ID | Yer | Ozet | Durum |
|---|---|---|---|
| GPT-D-1 | `office3d/serve.py:61` | Modul duzeyinde kosulsuz bekleme; import eden arac donmuyor | **ACIK** |
| GPT-D-2 | `superagent/00_charter/OFFICE_EVENT_CONTRACT.md:3` | Belgede "216 satir", gercek 230 | **ACIK** |
| GPT-D-3 | `tools/office_bridge.py:156` | Kapanmis wildcard CORS notu hala duruyor; belge gercekten genis erisim ima ediyor | **ACIK** |
| GPT-D-4 | `superagent/05_skills/SKILL_REGISTRY.md:23` | SKL-CRYPTO-001 rapor yolu her iki konumda da yok | **ACIK** |

---

## 2. Ic review bulgulari (Claude, VERIFIER)

| ID | Kaynak | Ozet | Durum |
|---|---|---|---|
| R160-O-1 | D-160 review | Arsiv olcum raporu `MEASURED` derken guncel spec `NOT_RUN`; makine-okunur bag yok. `MEASURED` sonucu guncel kollara ATFEDILEMEZ | **ACIK** |
| R167-O-1 | D-167 review | `ci_gate.py:409` sablon karsilastirmasi, kopyada kalan `D-NNN` yer tutucusunu sablonla esit sayiyor -> korunan yol kontrolu atlanir | **ACIK** |
| R167-O-2 | D-167 review | **Bagimsizlik kismi:** spesifikasyonu VERIFIER yaziyor, kod sonrasi review'u da ayni taraf yapiyor | **ACIK — yapisal** |
| R167-D-1 | D-167 review | Self-test gecici dizinleri repo icinde; surec oldurulurse kalir | **ACIK** |
| R167-D-2 | D-167 review | `limit_scan`: yol hicbir allowlist'te limitli degilse PASS; yanlis yazilmis yol sessizce gecer | **ACIK** |
| R167-D-3 | D-167 review | Raporlardaki SHA256 git blob (LF); Windows agaci CRLF -> diskten dogrulama tutmaz, belirtilmemis | **ACIK** |
| R167-D-4 | D-167 review | `ci_verify.ps1`'de iki kontrol ciktiyi `| Out-Null` ile yutuyor; FAIL'de teshis zayif | **ACIK** |
| R168-O-1 | D-168 review | Kabul testleri merge sonrasi CI kapsaminda kalmiyor | **KAPALI — D-168** (`ci_regression.txt` += `approvals 31`) |
| R168-O-2 | D-168 review | `tools/agent_loop.py:214` — ABORTED ve taninmayan durumda `row["ok"]` True kaliyor. Yurutme fail-closed, **sonuc sinyali degil** | **ACIK** |
| R168-O-3 | D-168 review | `scripts/ci_gate.py:488` — `--event local` + `--branch` yoksa karar ID'si checked-out daldan okunuyor; **yanlis hedefte `CI_GATE PASS` yazabiliyor** | **ACIK** |
| R168-O-4 | D-168 review | `tools/test_approvals.py:131` Test5 sureye bagli (`par < 0.5`); `approvals 31` ile CI yoluna girdi, yuklu makinede kod hatasi olmadan kirmizi verebilir. §1b "3 denemede yesil degil" DURMA KOSULU -> yanlis pozitif durus | **ACIK** |

---

## 3. Diger acik maddeler (karar/gap)

| ID | Ozet | Durum |
|---|---|---|
| G-1 | `[CAPABILITY_GAP: branch_protection_yok]` — GitHub plani private repo'da branch protection vermiyor (olculdu: 403, 2026-11-24). "Ajan merge etmez" yalniz disiplinle duruyor | **ACIK — plan sinirli** |
| G-2 | **AGENTS.md 16 KiB siniri:** 15.402 / 16.384 bayt, pay **982**. Asilirsa §8-§9 sessizce kesilir ve ajan baglamina girmez. Kapi YOK | **ACIK** |
| G-3 | D-151 A* yol planlama yazildi, **mover'a baglanmadi** (olcum: `tools/` ve `office3d/*.js` icinde atif 0) | **ACIK** |
| G-4 | Faz 0 olcum temeli yok: D-149'un 30 gorevi hic kosulmadi, D-166 eval runner baslamadi, cost/p95 logging yok | **ACIK** |
| G-5 | **BUILDER ve VERIFIER ayni model ailesinden** (Devin: Anthropic, Claude: Anthropic). Kolüzyon/ortak kor nokta riski. Ampirik isaret: bu 23 bulguyu cross-family bir denetim buldu | **ACIK — yapisal** |
| G-6 | Kilo Code'un OS sandbox'i Windows'ta **yok**; izin kurallari bilesim yoluyla asilabilir (saglayici dokumani kendisi soyluyor) | **ACIK — platform sinirli** |
| G-7 | `superagent/00_charter/REVIEW.md` korunan yol desenlerine girmiyor olabilir; inceleme sozlesmesi enjeksiyon yuzeyi | **ACIK — dogrulanacak** |

---

## 4. Onerilen karar paketleri

Bulgular dagınık degil, kume halinde. Onerilen gruplama:

| Paket | Bulgular | Niye birlikte |
|---|---|---|
| **P1 — Kapi butunlugu** | Y-1, Y-2, Y-13, Y-14, R167-O-1, R168-O-3 | Hepsi `ci_gate.py`; ayni dosyaya alti ayri PR acmak sabit maliyeti alti kez odetir |
| **P2 — Fail-open sonuc sinyali** | R168-O-2, GPT-O-1, GPT-O-3, GPT-O-5 | Ayni desen: islem basarisiz, donen deger basarili |
| **P3 — Olcumsuz PASS** | Y-7, Y-8, Y-12 | Ayni desen: bos/eksik olcumle kapi aciliyor (B-ailesi) |
| **P4 — Ofis guvenligi** | Y-11, Y-9, Y-10, GPT-D-3 | Hepsi ofis/kontrol duzlemi; Y-11 token sizintisi en kritigi |
| **P5 — CI kosu kimligi** | Y-3 | Tek basina; `verify.yml` donmus, ayri karar |
| **P6 — Olcum temeli (Faz 0)** | G-4, R160-O-1, GPT-O-2 | Eval runner + ilk baseline; digerlerinin olculebilmesi buna bagli |
| **P7 — Belge/envanter** | GPT-D-2, GPT-D-4, G-2 | Docs-only; AGENTS.md boyut kapisi disinda kod gerekmiyor |
| **P8 — Test kararliligi** | R168-O-4, R167-D-1 | CI'in yanlis pozitif kirmizi uretmesi |

**Sira onerisi:** P6 (olcum) -> P1 (kapi) -> P3 -> P4 -> P2 -> P8 -> P5 -> P7.
Gerekce: olcum temeli olmadan hicbir paketin etkisi dogrulanamaz; kapi ise
diger her seyin uzerinde durdugu zemin.

---

## 5. Bu defterin bakimi

- Yeni bulgu: bu dosyaya **hemen** eklenir, karar acilmasi beklenmez.
- Kapanis: ilgili karar merge edildiginde durum KAPALI yapilir ve **karar ID'si yazilir**.
- Kapanis iddiasi **olculur**: bulgunun atif verdigi kod parcasi master agacinda aranir.
- Bu dosya docs-only'dir; `superagent/` altinda oldugu icin karar ID'siz PR ile guncellenebilir.
