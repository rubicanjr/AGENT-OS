# D-183 REPORT — REVIEWER_KAYIT_DEFTERI (BUILDER: DSH)

ARCHITECT: claude (`claude-opus-5`) · BUILDER: DSH · VERIFIER: claude (planlanan) · COMMITTER: rubicanjr
Dal: `d-183-reviewer-kayit-defteri` (origin dalı ile güncel; son commit 3b1d487 = Faz A-2 errata)
TRUST: `origin/master` = 3f78977 — **bu oturumda `git fetch` YAPILMADI** (yalnız okuma ölçümü kullanıldı).
Tarih: 2026-11-26 · Bu rapor BUILDER çıktısıdır; commit, verify kaydı, yerel `role_gate --check` ve
`independent_audit` **yapılmadı** (kural gereği kullanıcının).

## 0. Beyanlar (dürüstlük)

- **builder_model:** Oturum **tur ortasında model değişti**: `deepseek-v4.1-flash` (ilk iki tur) →
  `z-ai/glm-5.3` (üçüncü turdan itibaren; model-agnostik kapı nedeniyle kimlik serbesttir, kayıt
  defterinde reviewer/model ayrı tutulur). BİLGİ GİZLENMEDİ, aynen yazıldı.
- **Bağımsızlık derecesi:** Aynı oturum ailesi, model değişimi occurred → "ayrı model" ile "aynı oturum"
  arası; §6.8'in işaret ettiği yapısal tekrar (ARCHITECT=reviewer=builder tarafı) bu kararda da VAR.
  Review, bağımsız oturumda yapılmalı; bu rapor onun yerine geçmez.
- **Kapsam:** Yalnız allowlist `unfrozen` dosyalarına yazıldı. `office_events.jsonl` tarafımdan
  DOKUNULMADI (bkz. §10).

## 1. Teslim edilen dosyalar (yol / satır / limit / SHA256)

| Dosya | Satır | Limit | SHA256 |
|---|---:|---:|---|
| `scripts/ci_gate.py` | 895 | 900 | `67998F820EFA2D8DC9C5BFAFE8C7743EB10AF20F10A9E34141A257AECA4624FD` |
| `superagent/00_charter/REVIEWER_REGISTRY.json` | 8 | 60 | `957C5A073AB9BEB39A7919EC048B27DAB877D415A42921FE10772E86BA1F708C` |
| `scripts/office_verifier_d183.ps1` | 113 | 115 | `B02F813F81F884ABA0FB7F8775C8BACE675A4C7BD9898F41ADC0DD546AE5DF3C` |
| `superagent/05_skills/yordam/references/review_yordami.md` | 81 | 220 | `6CF47D6BFE514C5A15A77D698922906FF43F071BA0C78A39D50F7144A88577C7` |

Numstat (`git diff --numstat origin/master --`): `ci_gate.py 69+/9-`, `review_yordami.md 34+/0-`;
yeni (untracked): `REVIEWER_REGISTRY.json`, `office_verifier_d183.ps1`.

## 2. Kabul kriterleri (§8) — komut + çıkış kodu

Brief §8'de numaralanmış **yedi** kriter var (1-7); sekizinci satır olarak §11 ERRATA'nın
zorunlu kıldığı ek ölçüm eklendi. Her satırda koşulan komut ve ölçülen çıkış kodu:

1. **K1 — self-test exit 0, ≥10 yeni defter testi:** `python scripts/ci_gate.py --self-test` →
   `SELFTEST PASS (88/88)`, `exit=0`. Yeni testler: R01-R10 (§8.1 listesindeki on davranışın tamamı).
2. **K2 — taban 78'in altına düşmez, ≥88 beklenir:** aynı komut → `88/88`; taban 78,
   beklenen ≥88 → **88** ölçüldü (§11 ERRATA'ya uygun: sayı rapora yazılır, ci_regression.txt'e dokunulmaz).
3. **K3 — bayt-eşit verifier kopyası:** `python scripts/verifier_copy_check.py` →
   `[OK] sablonla bayt-esit (sablon D-139 -> D-183): scripts/office_verifier_d183.ps1`,
   `COPY_CHECK PASS`, `exit=0`. Bayt kanıtı: 6937 = 6937 bayt; fark yalnız offset 5/6 ve 779/780'de
   `3→8`, `9→3` (D-139 → D-183); 113 CRLF korundu, BOM yok.
4. **K4 — `scripts/` altında başka dosya değişmez:** `git status --short` → `scripts/` altında yalnız
   `M scripts/ci_gate.py` (karar dosyası) ve `?? scripts/office_verifier_d183.ps1` (kararın yeni
   verifier'ı); **başka scripts/ dosyası değişmedi** (`ci_regression.txt`, `office_verifier_d139.ps1`,
   `verifier_copy_check.py`, `ci_verify.sh` temiz).
5. **K5 — hiçbir koşul gevşetilmedi:** kanıt (a) self-test 78 → 88 (yalnız EKLEME), (b) silinen 9 satırın
   tamamı kriter 6'nın açık istisnası (§7), (c) gevşetilen koşul listesi: **BOŞ** (§6.3).
6. **K6 — içerik satırı silinmez (istisna hariç):** `git diff origin/master -- scripts/ci_gate.py`
   → 9 silinen satır; tamamı eski `REVIEWERS`/`KRITIK_REVIEWER` demeti ve bunları tüketen
   `check_review` satırları — tek tek liste ve gerekçe §7'de. Diğer dosyalarda silme YOK
   (`review_yordami.md 34+/0-`, yeni dosyalarda 0-).
7. **K7 — üç tohum kayıt, yeni reviewer YOK:** `REVIEWER_REGISTRY.json | ConvertFrom-Json` →
   `version=1 sayi=3`; `claude|claude_session|True`, `human|bos_ya_da_https|True`,
   `devin-separate-session|devin_session|False`. Bu kararla deftere **yeni kimlik eklenmedi**.
8. **§11 ERRATA uyumu:** `git status --short scripts/ci_regression.txt` → boş çıktı (dosya
   değişmedi); `ci_verify.sh`'e sayaç mekanizması EKLENMEDİ (frozen). Errata'nın "ci_gate sayısı
   raporda yazılır" hükmü K2'de uygulandı.

## 3. TRAP-A..E — her tuzak nasıl sağlandı

- **TRAP-A (defter PR head'den okunursa karar geçersiz):** `registry()` yalnız
  `show(root, TRUST, REGISTRY)` okur ve `resolve(root, TRUST)` başarısızsa daha girmeden `None`
  döner; head/base fallback YOK. Kanıt: **M2 mutasyonu** — `if raw is None:` satırına
  `show(root, "HEAD", REGISTRY)` fallback'ı eklendiğinde self-test R01 KIRMIZI oldu (87/88, exit=1).
  Ayrıca test düzeni kanıtı: defter varyasyonları `origin/master`'ı ilerletir, `master` ve PR dalı
  değişmez (`regvar()`) — defterin TRUST'tan okunduğu davranışın kendisi test ediliyor.
- **TRAP-B (`kritik` truthy kontrolü kapiyi acar):** koşul `ent.get("kritik") is True`
  (tam `True`; `"evet"`, `1`, `"true"` geçmez). Kanıt: **M1 mutasyonu** — `is True` → `bool(...)`
  yapıldığında self-test R06 KIRMIZI (87/88, exit=1); R05 (alan eksik → FAIL) ayrı test.
- **TRAP-C (defter okunamazsa eski demete dönüş YASAK):** yok/bozuk JSON/`version != 1` → `registry()`
  `None` döner, `check_review` fail-closed FAIL verir, eski `("claude","human")` demetine dönüş kodu
  YOK. Kanıt: R01 (defter yok), R02 (bozuk JSON), R03 (`version=2`) — üçü de FAIL bekler, üçü de YEŞİL.
- **TRAP-D (`url_tipi` regex değil enum'dur):** `URL_TIPI` kodda sabit sözlük
  (`claude_session`/`devin_session`/`bos_ya_da_https`/`yok`); veri dosyasından ham regex okunmaz.
  Kanıt: R07 (enum dışı `"hayir"` → FAIL), R08 (uyuşmayan desen → FAIL), R10 (geçerli → PASS).
- **TRAP-E (`scripts/**` tamamen dondurulmaz):** allowlist `scripts/ci_gate.py` +
  `scripts/office_verifier_d183.ps1`'i unfrozen açtı (D-177/D-178/D-180/D-182'deki dört yapısal
  imkansızlık tekrarlanmadı); `ci_regression.txt` §11 ERRATA gereği FROZEN kaldı ve değişmedi (K8).

## 4. Mutasyonlar (uygula / ölç / geri al; taban yeniden ölçüldü)

| # | Mutasyon (uygulanan tek satır) | Ölçüm | Sonuç | Geri al sonrası taban |
|---|---|---|---|---|
| M1 | `check_review`: `ent.get("kritik") is True` → `bool(ent.get("kritik"))` (TRAP-B) | `python scripts/ci_gate.py --self-test` | `[FAIL] R06 kritik truthy ama True degil ('evet') -> FAIL` · `SELFTEST FAIL (87/88)` · `exit=1` | `SELFTEST PASS (88/88)` · `exit=0` |
| M2 | `registry()`: `if raw is None: return None` → `if raw is None: raw = show(root, "HEAD", REGISTRY)` (TRAP-A) | aynı | `[FAIL] R01 defter TRUST'ta yok -> FAIL (fail-closed; eski demete donulmez)` · `SELFTEST FAIL (87/88)` · `exit=1` | `SELFTEST PASS (88/88)` · `exit=0` |

Her mutasyondan sonra mutasyon kelimesi kelimesine eski haline getirildi; iki geri alımın ardından
taban iki kez yeniden ölçüldü ve her ikisinde 88/88 exit 0 okundu. Uygulama/ölçüm/geri alma dışında
hiçbir dosya bu adımlarda değişmedi.

## 5. BOZUK GİRDİ denemesi

- **Deneme:** `%TEMP%\bozuk_allowlist.json` içine kesik JSON yazıldı:
  `{"decision": "D-183", "unfrozen": [` → `python scripts/ci_gate.py --frozen-only --allowlist <bozuk>` →
  çıktı `FROZEN_ERROR allowlist okunamadi`, **exit=2** (fail-closed; ölçüm yapılmadı, geçilmedi).
  Geçici dosya silindi (`cleanup=True`); repo içine/disine kalıcı yazma olmadı.
- **Destek:** aynı sınıf kapı içi test R02 (defter bozuk JSON → FAIL) self-test'te YEŞİL.

## 6. Ölçümler: öncesi → sonrası

- **Self-test:** önceki tur bazı `78/78` (835 satırlık dosya, ölçüm D-183 öncesi) → son
  `SELFTEST PASS (88/88)`, `exit=0` (+10: R01-R10). Beklenen ≥88 → **sağlandı**.
- **Satır sayıları:** `scripts/ci_gate.py` **835 → 895** (limit 900); `review_yordami.md`
  47 → 81 (limit 220); `REVIEWER_REGISTRY.json` 8 (limit 60); `office_verifier_d183.ps1` 113 (limit 115).
- **Gevşetilen koşul listesi: BOŞ.** Kaldırılan koşul yok; değişen yalnız barın yeri:
  koddaki sabit demet → kurutta duran veri dosyası. Tohum veriyle etkin küme aynıdır
  (kritik PR'da geçerli reviewer: claude, human); yeni kimlik eklemek artık kendi kapisinden
  (bagimsiz review) geçmek zorundadir — **yönetim katılaşmıştır**. D-175 K1-K4, `report_sha256`,
  `reviewed_sha` ata koşulu, `kanit >= 3`, alt-kimlik yasağı, `reviewer != builder` aynen korundu.

## 7. Silinen 9 satır (kriter 6 gereği tek tek)

Kaynak: `git diff origin/master -- scripts/ci_gate.py` (silinen satırların tamamı):

1-2. `REVIEWERS = {"claude": ..., "human": ..., "devin-separate-session": SESSION_RE}` (2 satır) —
     kriter 6 istisnası: sabit demetin yerini `registry()` + `REVIEWER_REGISTRY.json` aldı.
3. `KRITIK_REVIEWER = ("claude", "human")` — istisna: kritik kümesi defterdeki `kritik is True`
   alanına taşındı.
4. `# Review kaydi: reviewer turu -> session_url deseni...` yorumu — tanımladığı demet kalktı;
   yerine D-183 enum/TRUST yorumları yazıldı.
5. `tur = isinstance(who, str) and who in REVIEWERS` — istisna: `who` artık defterde aranır
   (`ent = reg.get(who)`; `tur = ent is not None`).
6. `r.chk("review `reviewer` alani var ve gecerli: %s" % (" | ".join(REVIEWERS), ...)` — istisna:
   mesaj `sorted(reg)` (defter içerikleri) ile aynı kontrolü verir.
7. `if critical: r.chk(... "reviewer yalniz %s" % KRITIK_REVIEWER ...)` — istisna: aynı kontrol
   `ent.get("kritik") is True` ile yapılır (TRAP-B kasıtlaması EKLENDİ, gevşetilmedi).
8-9. `r.chk("review session_url reviewer turune uygun ...", ... REVIEWERS[who].fullmatch(url))`
   (2 satır) — istisna: desen kaydın `url_tipi` enum değerinden sabit sözlükten alınır
   (`reg_url`); tanımsız enum → kayıt geçersiz (TRAP-D kasıtlaması EKLENDİ).

Toplam: 9 silinen satırın 9'u da kriter 6'nın açık istisnası kapsamındadır; istisna dışı silme 0'dır.

## 8. DÜŞÜK bulgu (beyan)

**BULGU-D-183-D1 (DÜŞÜK):** `scripts/ci_gate.py` 895/900 — payı yalnız 5 satır (INC-06: "PAY BIRAK").
Bu karar için sınır aşılmadı ve test ekleme alanı tükendi durumda; D-184+ kapı değişikliği bu dosyada
yapısal alan (supersession ya da modül bölme) gerektirebilir. Acil eylem gerektirmez; sonraki kararın
brief'ine not edilmelidir.

## 9. Altyapı notu (gizlenmedi)

Bu kararda toplam **dört oturum** açıldı; **ikisi** sağlayıcı hatasıyla öldü:
(1) timeout — 174K token'da yanıt gelmedi; (2) `429 provider capacity exhausted`.
Kalan iki oturum işi tamamladı (bu rapor dahil). Ek gözlem: ücretsiz katman bu iş yükü için
**güvenilmez**; kritik kararlarda ücretli/sabit sağlayıcı önerilir. Model geçişi §0'da beyan edildi.

## 10. Gaps / COMMITTER notları

- `office_events.jsonl` çalışma ağacında kirli (+14 satır; son kayıt 2026-11-25T12:46:35Z, D-174 —
  oturum öncesi runtime yazısı, BUILDER DOKUNMADI). **Bu dosya D-183 PR'ina EKLENMEMELİ**
  (gate kuralı: journal PR içinde değişemez → kapı FAIL verir). Committer yalnız allowlist
  yollarını eklemeli; `git add -A` YOK.
- QA self-report `superagent/04_docs_memory_context/qa_reports/D-183.json` bu oturumda
  **yazılmadı** (kullanıcı talimatı yalnız rapordu) — eksik; sonraki adım.
- Bağımsız review (`D-183_INDEPENDENT_REVIEW.md` + `qa_reports/D-183-review.json`) YOK —
  korunan yol PR'ı için zorunlu; review'dan sonra kapanış yolları dışı değişiklik DELTA REVIEW ister.
- `git fetch origin` bu oturumda koşulmadı; TRUST ölçümleri mevcut `origin/master` (3f78977)
  üzerinden. PR açılmadan önce committer `git fetch origin && git merge origin/master` (Faz A-2
  taban bloğu) koşmalı.
- Commit / verify / yerel denetim yapılmadı: yukarıdaki tüm PASS'ler BUILDER ölçümüdür; PASS ancak
  CI yeşil kanıtıyla ilan edilir (ROLE_SEPARATION §8).

— BUILDER: DSH (deepseek-v4.1-flash → z-ai/glm-5.3), 2026-11-26. DUR.
