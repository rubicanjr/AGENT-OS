# GITHUB KAYNAK TARAMASI — D-180 (SALT-OKUR)

**Tarih:** 2026-11-25 · **Karar:** D-180 · **Faz:** B
**Model kimligi:** Devin (Cognition AI); oturum icinde degisen model kimligi gozlenmedi.
**Kapsam:** yalniz public GitHub API metadata'si. Twitter/X ve diger sosyal platformlar taranmadi.

---

## 1. Kosum ozeti

| Olcum | Deger |
|---|---:|
| GitHub API cagrisi | **40 / 40** |
| Taranan benzersiz repo | **136** (133 arama sonucu + 3 hedefli aday) |
| Detayli metadata'si olculen aday | **14** |
| Sert elemeyi gecip tabloya giren | **14** |
| Elenen | **7** |
| Klonlama / kurulum / calistirma | **0** |
| Twitter/X taramasi | **0** |

API sayaci konservatif yazildi: 1 sema sondaji + 1 basarisiz agir GraphQL denemesi (HTTP 502) + 4 arama GraphQL kosusu + 5 aday-detay GraphQL kosusu + 14 contributors REST cagrisi + 13 kod-arama denemesi (HTTP 404; kapasite gap'i asagida) + 2 commit-tarih dogrulama GraphQL cagrisi = 40. Rate limit yenmedi; 40. cagridan sonra API kullanimi durduruldu.

**Not:** `promptfoo/promptfoo`, `confident-ai/deepeval` ve `letta-ai/letta` arama sonucu listelerinde ilk siraya girmedigi halde bilinen hedefli aday olarak yalniz API metadata'siyle olculdu; bu durum gizlenmedi.

**136 sonucun dagilimi:** 14 detayli aday + 7 raporlanan eleme + 115 detaylandirilmamis arama sonucu. 115 icinde 22'si lisans-belirsiz (`license` bos/`NOASSERTION`), 13'u `pushedAt` olcumuyle 180 gunden eski ya da archived; kalan 80'i lisansli/aktif gorunse de soru eslesmesi zayif kaldigi ya da 40-cagri limiti doldugu icin detaylandirilmadi. Bu 80 icin "ilgisiz" ve "limitte bekledi" ayrimi olculemedi: `[OLCULEMEDI: search_residue_disposition]`.

---

## 2. Olcum notasyonu

Clickbait hucreleri `isaret_sayisi | y/c y/k readme issue hype` bicimindedir:

- `y/c` = yildiz / commit; esik `> 50`
- `y/k` = yildiz / katkici; esik `> 2000`
- `readme` = en buyuk kok README bayti / `diskUsage`; esik `> %30`
- `issue` = kapali / (acik + kapali) issue; esik `< 0.30`
- `hype` = baslik/aciklamada abarti ifade sayisi; esik listesi brief'te
- `isaret_sayisi` bu bes olcumden esigi geçenlerin sayisidir; nitel puan degildir

`Son commit` alani default branch hedef commit'inin `committedDate` degeri ve kisa SHA'sidir; `pushedAt` yerine bu alan kullanildi.

**Sert eleme metadata ozeti:** 14/14 adayda `.github/workflows` kok metadata'sinda bulundu; 7/14 adayda ayrica kok `test`/`tests` dizini bulundu (`promptfoo`, `deepeval`, `mem0`, `pydantic-ai`, `python-sdk`, `mcp-toolbox`, `LightAgent`). Bu nedenle E4 (test dizini ve CI birlikte yok) hicbir adayda olusmadi. 14/14 adayda kok `LICENSE` veya `LICENSE.md` blob'u goruldu; ancak dosya icerigi okunmadigi icin lisans turu yalniz GitHub `licenseInfo` alanina dayanir: `[OLCULEMEDI: license_file_content]`.

**ADOPT verilmedi.** Brief kurulumu/calistirmayi yasakladigi icin "oldugu gibi kullanilabilir" kosulu hicbir repo icin dogrulanamadi. Hayatta kalan tum adaylar icin karar onerisi bu nedenle en yuksek **ADAPT**'tir.

---

## 3. S1 — checkpoint / resume / kill-restore

Bagli bosluk: D4 guvenilirlik. Arama agirlikli olarak `checkpoint`, `resume`, `persistent state`, `lightweight agent` terimleriyle yapildi.

| Repo | Lisans | Son commit | Yildiz | Katkici | Clickbait | Karar |
|---|---|---|---:|---:|---|---|
| [wanxingai/LightAgent](https://github.com/wanxingai/LightAgent) | Apache-2.0 | 2026-11-15 `f8083ab0` | 1251 | 29 | **0** \| 5.56 43.1 1.61% 0.94 0 | ADAPT |
| [statelyai/agent](https://github.com/statelyai/agent) | MIT | 2026-11-25 `75ba3d63` | 507 | 11 | **0** \| 0.39 46.1 0.14% 0.50 0 | ADAPT |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | MIT | 2026-11-24 `f9610536` | 45417 | 295 | **0** \| 6.20 154.0 0.00% 0.80 0 | ADAPT |
| [cloudflare/agents](https://github.com/cloudflare/agents) | MIT | 2026-11-25 `c6cbe458` | 6142 | 78 | **0** \| 2.96 78.7 0.02% 0.83 0 | ADAPT |
| [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) | MIT | 2026-11-25 `77237aec` | 61258 | 396 | **0** \| 18.62 154.7 0.01% 0.85 0 | ADAPT |

Yorum sinirlari: bu tablo mekanizmanin uygulandigini kanitlamaz; yalnizca metadata ve arama eslesmesiyle aday listeler. `stdlib-only` ya da bagimlilik sayisi API metadata'sindan olculemedi.

## 4. S2 — deterministik degerlendirme denetleyicisi

Bagli bosluk: D-176, D7. Arama `deterministic assertions`, `regex`, `json`, `grader` terimleriyle yapildi.

| Repo | Lisans | Son commit | Yildiz | Katkici | Clickbait | Karar |
|---|---|---|---:|---:|---|---|
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | MIT | 2026-11-25 `4a30804e` | 27674 | 404 | **0** \| 2.56 68.5 0.00% 0.87 0 | ADAPT |
| [confident-ai/deepeval](https://github.com/confident-ai/deepeval) | Apache-2.0 | 2026-11-25 `9ec5e765` | 19663 | 351 | **0** \| 1.83 56.0 0.01% 0.57 0 | ADAPT |
| [Giskard-AI/giskard-oss](https://github.com/Giskard-AI/giskard-oss) | Apache-2.0 | 2026-11-22 `e48ca61d` | 5972 | 94 | **0** \| 0.55 63.5 0.01% 0.94 0 | ADAPT |

Bu soru icin en dogrudan aday `promptfoo/promptfoo`; ancak regex/json_exact/komut-exit benzeri olcutlerin hangi dosyada oldugu API metadata'siyle dogrulanmadi.

## 5. S3 — bellek sikistirma ve geri getirme

Bagli bosluk: D2 bellek. Arama `memory compaction`, `memory retrieval`, `agent memory` terimleriyle yapildi.

| Repo | Lisans | Son commit | Yildiz | Katkici | Clickbait | Karar |
|---|---|---|---:|---:|---|---|
| [mem0ai/mem0](https://github.com/mem0ai/mem0) | Apache-2.0 | 2026-11-25 `a330119b` | 69465 | 412 | **0** \| 25.88 168.6 0.02% 0.79 0 | ADAPT |
| [letta-ai/letta](https://github.com/letta-ai/letta) | Apache-2.0 | 2026-10-18 `8816d3a8` | 25543 | 155 | **0** \| 3.42 164.8 0.00% 1.00 0 | ADAPT |
| [vectorize-io/hindsight](https://github.com/vectorize-io/hindsight) | MIT | 2026-11-25 `00c9d19e` | 63358 | 291 | **0** \| 14.67 217.7 0.00% 0.93 0 | ADAPT |

`mem0` ve `hindsight` retrieval tarafinda daha guclu eslesme verdi; compaction ile retrieval'in ayni olculmus yontemde birlestigi metadata'dan dogrulanamadi.

## 6. S4 — typed tool/skill semasi, kesif ve surumleme

Bagli bosluk: D3 tool/skill. Arama `tool schema`, `typed tools`, `MCP`, `versioning` terimleriyle yapildi.

| Repo | Lisans | Son commit | Yildiz | Katkici | Clickbait | Karar |
|---|---|---|---:|---:|---|---|
| [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | MIT | 2026-11-25 `ffbcf3ec` | 21387 | 666 | **0** \| 3.52 32.1 0.01% 0.74 0 | ADAPT |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | MIT | 2026-11-05 `77001c96` | 24965 | 197 | **0** \| 22.45 126.7 0.02% 0.78 0 | ADAPT |
| [googleapis/mcp-toolbox](https://github.com/googleapis/mcp-toolbox) | Apache-2.0 | 2026-11-24 `958b5629` | 16950 | 180 | **0** \| 6.88 94.2 0.00% 0.81 0 | ADAPT |

MCP hatti kesif ve sema icin en dogrudan aday grubudur; surumleme davranisi yalniz metadata'dan olculemedi.

---

## 7. Elenenler

Eleme kodu brief'teki sert eleme tablosudur. Birden fazla kosul olculduyse ikisi de yazildi.

| Soru | Repo | Eleme kodu | Kanit |
|---|---|---|---|
| S1 | [PrimeIntellect-ai/prime-agent](https://github.com/PrimeIntellect-ai/prime-agent) `cc23528c` | **E1** | API `license.spdxId=NOASSERTION` |
| S2 | [disler/llm-prompt-testing-quick-start](https://github.com/disler/llm-prompt-testing-quick-start) `e30ab630` | **E1+E2** | license alani bos; son commit 2024-03-10 |
| S2 | [benchflow-ai/awesome-evals](https://github.com/benchflow-ai/awesome-evals) `6697ae60` | **E1+E6** | `NOASSERTION`; awesome-liste kalibi |
| S3 | [NevaMind-AI/memU](https://github.com/NevaMind-AI/memU) `dbd0a1b5` | **E1** | API `license.spdxId=NOASSERTION` |
| S3 | [TencentCloud/TencentDB-Agent-Memory](https://github.com/TencentCloud/TencentDB-Agent-Memory) `3eb5b04f` | **E1** | API `license.spdxId=NOASSERTION` |
| S3 | [coleam00/claude-memory-compiler](https://github.com/coleam00/claude-memory-compiler) `54eddd70` | **E1+E2** | license alani bos; son commit 2026-04-06 |
| S4 | [vercel/ai](https://github.com/vercel/ai) `aa7cb79b` | **E1** | API `license.spdxId=NOASSERTION` |

E2 olcumu icin 180 gun esigi ve default-branch commit tarihi kullanildi. `openai/swarm` gibi zayif eslesmeler soru eslesmesi yeterince acik olmadigi icin TRAP-G geregi rapora alinmadi.

---

## 8. CREATE_MISSING cikan sorular

**Kesin CREATE_MISSING karari verilemedi:** `[OLCULEMEDI: implementation_proof]`. Dort soru icin aktif ve GitHub `licenseInfo` alani dolu ADAPT adaylari var; ancak bu adaylarin aranan mekanizmalari gercekten uyguladigi dosya-ici kanitla dogrulanmadi. Bu nedenle "kimse cozmemis" hükmü de "kesin cozuldu" hükmü de verilmez.

Nuans: AGENT-OS icinde dis kod kopyalanamayacagi ve cekirdek stdlib-only hedefi korunacagi icin uygun desenlerin yeniden yazilmasi gerekebilir; bu, brief'in tanimladigi CREATE_MISSING karari degildir. S1'de stdlib-only/az-bagimlilik kosulu ayrica `[OLCULEMEDI: dependency_count]` olarak acik kaldi.

---

## 9. CAPABILITY_GAP ve OLCULEMEDI beyanlari

- `[CAPABILITY_GAP: github_code_search_api_404]` — REST kod-arama denemeleri HTTP 404 dondü; bu nedenle ozellik-dosya yolu kaniti uretilemedi. Bu denemeler API sayacina dahil edildi.
- `[OLCULEMEDI: license_file_content]` — kok LICENSE blob'unun varligi metadata'dan olculdu; lisans dosyasinin icerigi okunmadigi icin SPDX turu dosyadan bagimsiz dogrulanmadi.
- `[OLCULEMEDI: dependency_count]` — pyproject/package manifest icerikleri okunmadi; bagimlilik sayisi olculmedi.
- `[OLCULEMEDI: implementation_proof]` — checkpoint, regex/json grader, compaction ve tool-schema mekanizmalarinin kod icindeki kesin yeri dogrulanmadi.
- `[OLCULEMEDI: versioning_behavior]` — S4 icin sema surumleme davranisi metadata'dan cikarilamadi.
- `[OLCULEMEDI: exact_search_context]` — repository search sonuclari eslesen README baglamini vermedigi icin eslesme baglami ancak sorgu terimleriyle raporlanabilir.
- Private repo veya `[GH-403]` ile karsilasilmadi.
- Hicbir repo README'si talimat olarak islenmedi; hicbir repo icerigi calistirilmadi.

---

## 10. Sonuc

- En guclu aday kumeleri: S1 icin `LightAgent`/`statelyai`/`langgraph`, S2 icin `promptfoo`/`deepeval`/`giskard`, S3 icin `mem0`/`letta`/`hindsight`, S4 icin `pydantic-ai`/MCP `python-sdk`/`mcp-toolbox`.
- Hayatta kalan 14 adayin tamaminda clickbait isaret sayisi **0** olculdu; bu nedenle 3+ isaret uzerinden otomatik REJECT onerisi olusmadi.
- Karar onerileri baglayici degildir; ARCHITECT + kullanici karar verir. Bu rapor kod, lisans metni veya README icerigi aktarmaz.
