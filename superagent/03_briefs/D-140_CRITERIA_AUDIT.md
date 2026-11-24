# D-140 CRITERIA_AUDIT — AGENT OS'un 14 kritere gore denetimi

## Gercek Durum (kanita bagli)
- Olcum tabani: `master` `a11c484` (2026-11-22). `tools/` bu commit'te D-139 / D-145 dallariyla AYNIDIR (o dallar `tools/`'a dokunmaz); asagidaki `dosya:satir` atiflari `master` icindir.
- Yontem: yalniz repo ici kanit (dosya:satir, self-test adi). Kod KOSULARAK olculen tek sey regresyon setidir (13 modul `--self-test`, bu oturumda exit 0). Efor sutunu `[ESTIMATED]`'dir.
- Kriter listesi tek bir yazarin 26 urunluk analizinden gelir; **evrensel standart degildir**. "VAR" = repo icinde calisan ve test edilen mekanizma; belge/spec tek basina "VAR" sayilmadi.
- Acik PR'lardaki mekanizmalar (D-139 CI kapisi PR #2, D-145 servis yoneticisi PR #4) **merge edilmedi**; puanlara KATILMADI, ayri not edildi.
- Kullanilan skill kaynaklari: `superagent/05_skills/SKILL_REGISTRY.md` (measurement_status kurali, satir 29-38), `superagent/05_skills/skill_ops_playbook.md` (INC siniflari, satir 30-55).

## Ozet
| # | Kriter | Puan |
|---|---|---|
| 1 | Izin ve politika zorlamasi | KISMI |
| 2 | MCP ile arac erisimi | YOK |
| 3 | Ajan eylemlerinin denetim kaydi | KISMI |
| 4 | Oturum ici baglam yonetimi | KISMI |
| 5 | OpenTelemetry ile izleme | YOK |
| 6 | A2A ajanlar arasi protokol | YOK |
| 7 | Ajanin kendine ait kimligi | KISMI |
| 8 | Baska platformdaki ajanlara is devretme | YOK |
| 9 | Platform uyumluluk sertifikasi | KAPSAM DISI |
| 10 | Oturumlar arasi izolasyon | KISMI |
| 11 | Uzun sureli bellegin nerede tutuldugu | VAR |
| 12 | Calisan ajani durdurma mekanizmasi | KISMI |
| 13 | Dayanikli yurutme (checkpoint/retry/resume) | KISMI |
| 14 | Sayiyla belirtilmis azami calisma suresi | KISMI |

Sayim: VAR 1 · KISMI 8 · YOK 4 · KAPSAM DISI 1.

## Kriter kriter

### 1. Izin ve politika zorlamasi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Rol/eylem izni + BUILDER≠COMMITTER ayrimi: `tools/role_gate.py:7-8,61-78` (bilinmeyen rol DENY :63, izinsiz eylem DENY :64, `actor_separation` :77). Kontrol duzlemi: 8 niyetlik izinli liste `tools/office_control.py:21`, liste disi `kind_not_allowed` :111, Origin + token (`secrets.compare_digest`) :146-147. Arac onay politikasi: `tools/approvals.py:17-20` (8 karar, `allow/prompt/forbidden`), kural esleme :50-84, zorlama :236. |
| Eksik | Niyet kademesi {READ otomatik, WRITE onayli, DESTRUCTIVE bloklu} yalniz HEDEF olarak yazili (`AGENTS.md` §7); `office_control`'de kademe yok, 8 niyetin tamami ayni token'la kosar. Egress politikasi belge (`superagent/03_security_governance/egress_allowlist_policy.yaml:23` deny-by-default) ama `tools/*.py` icinde `egress` gecen kod YOK (grep = 0) -> zorlanmiyor. |
| Risk | Token'i ele geciren `commit` dahil her niyeti kosar; ag cikisi yapan bir modul eklenirse onu durduran kod kapisi yok. |
| Oneri | D-126 ile birlikte: niyet kademesi tablosu + WRITE icin onay karti; egress icin tek `urlopen` sarmalayicisi + host izinli listesi (stdlib). |
| Efor | Orta `[ESTIMATED]` (guvenlik-kritik: tam brief + bagimsiz review) |

### 2. MCP ile arac erisimi — YOK
| Alan | Icerik |
|---|---|
| Mevcut durum | MCP istemcisi/sunucusu yok. Tek iz: onay karari adi `ApprovedMcpPolicyAmendment` (`tools/approvals.py:17`) ve ayni dosyadaki gap notu (:5 `network_mcp_policy_amendment`). |
| Risk | Dis araclarla standart baglanti yok; her entegrasyon ozel kod ister. MCP eklenirse yeni saldiri yuzeyi (arac zehirleme, yetki genislemesi). |
| Oneri | ONCE tasarim notu: yalniz stdio, yalniz READ kademesi (status/board/health) sunan stdlib JSON-RPC sunucusu; WRITE niyetleri MCP'den ACILMAZ. Uygulama D-126'dan sonra. |
| Efor | Tasarim notu kucuk; uygulama orta `[ESTIMATED]` |

### 3. Ajan eylemlerinin denetim kaydi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Journal: `office_events.jsonl`, sema `tools/office_stream.py:20-23` (`seq, ts, decision_id, task_id, role, action, status, detail, evidence_sha256`), dogrulama + sirali `seq` ile ekleme :60-71, yol hapsi :25-29, bozuk satir icin sentinel :73. Bagimsiz denetim K1-K6: `tools/independent_audit.py:30-64`. Verify kayitlari: `tools/role_gate.py:10-11`. Olay siniflari: `tools/incident_log.py:14-22` (INC-01..), `skill_ops_playbook.md:30-55`. |
| Eksik | Kayit zinciri yok: `evidence_sha256` yalniz `detail`'in ozeti (:68), onceki satira bagli degil -> satir silme/degistirme sonradan saptanamaz. Sure, ust islem (`parent_id`), model, kullanim/maliyet alanlari yok. Append-only yalniz kural (dosya izni/kilit yok). |
| Risk | Denetim kaydi kurcalamaya karsi kanit uretmez; LLM cagrilari eklendiginde kim/ne kadar/ne surdu sorulari yanitlanamaz. |
| Oneri | Sema v2 (GERIYE UYUMLU, yeni alanlar opsiyonel): `parent_seq, start_ts, end_ts, level, model, usage, cost, prev_sha256`; zincir dogrulayan `--verify-chain`. Eski D-117 satirlari gecerli kalir. |
| Efor | Kucuk-orta `[ESTIMATED]`; `office_stream.py` korunan yol -> guvenlik-kritik |

### 4. Oturum ici baglam yonetimi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Sikistirma politikasi: guvenlik siniflari S0-S4 `tools/compaction_policy.py:4-6`, kod/veri uzantilari sikistirilmaz :8, kimlik bilgisi deseni :7, `compress` :56, butceye sigdirma + feda sirasi `fit_budget` :126. Geri getirilebilir saklama (CCR) :31-48. Prompt montaji: `tools/prompt_assembly.py`. Bellek geri cagirma feda sirasi: `tools/memory_recall.py:32`. |
| Eksik | Baglam limitinin belirli bir yuzdesinde otomatik tetik yok (esik sayisi bulunamadi); sikistirma cagiran tarafin kararidir. Gercek model oturumunda olculmedi. |
| Risk | Uzun oturumda baglam tasmasi ya da sessiz kirpma (AGENTS.md §10: >150k token'da gorev karismasi yasandi). |
| Oneri | Tasarim notu: limitin %75'inde ozet checkpoint'i (donmus modullere dokunmadan, D-126 adapter'inda). |
| Efor | Kucuk (not) `[ESTIMATED]` |

### 5. OpenTelemetry ile izleme — YOK
| Alan | Icerik |
|---|---|
| Mevcut durum | OTel SDK/exporter yok (paket kurulumu yasak). Yerel iz VAR ama OTel degil: `tools/tracing.py:5` (4 olay tipi), JSONL satiri `run_id, timestamp, event_type, data` :60-70, gizli deger temizleme `scrub` :17. `trace_id/span_id/parent_span_id`, sure ve OTLP cikisi yok. |
| Risk | Standart araclarla (Jaeger, Tempo vb.) goruntulenemez; iz ile journal birbirine bagli degil. |
| Oneri | Paketsiz: journal v2 + trace'ten OTLP/JSON (`resourceSpans`) ureten stdlib disa aktarici; alan adlari OpenInference sozlugune eslenir (dis iddia: D-144'te dosya:satir ile dogrulanacak, su an `UNVERIFIED`). Canli OTLP gonderimi YOK -> gap beyani. |
| Efor | Kucuk-orta `[ESTIMATED]` |

### 6. A2A ajanlar arasi protokol — YOK
| Alan | Icerik |
|---|---|
| Mevcut durum | Yalniz spec: `superagent/06_multi_agent_swarm/a2a_governance_spec.md:17` ("bu dosya A2A runtime baglamaz"), :141 `[CAPABILITY_GAP: a2a_runtime]` -> tek ajan modu. |
| Risk | Dusuk (tek kisilik yerel kullanim). Spec ile kod arasindaki fark "var" sanilabilir. |
| Oneri | Simdilik uygulama yok; MCP notuyla birlikte tek sayfalik karar: A2A gercekten gerekli mi? |
| Efor | Not: kucuk `[ESTIMATED]` |

### 7. Ajanin kendine ait kimligi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Kimlik = beyan edilen `id` + `role` metni: `tools/role_gate.py:61-64`; verify kaydinda `builder_actor` / `verifier_actor` :10-11; ayni aktor commit edemez :77. |
| Eksik | Kimlik KANITLANMAZ: herhangi bir cagiran istedigi `actor`'u yazar. Kontrol token'i tek ve paylasimlidir (`tools/office_control.py:147`), ajan basina degildir. |
| Risk | Rol ayrimi durust cagiran varsayar. (D-139, PR #2, merge edilmedi: `verifier_actor=github-actions` kaydini Actions run URL'sine baglar; bu, olcen tarafin kimligini dis kanitla destekler.) |
| Oneri | Ajan basina ayri token + journal'da `agent_id`; D-126 anahtar yonetimiyle birlikte. |
| Efor | Orta, guvenlik-kritik `[ESTIMATED]` |

### 8. Baska platformdaki ajanlara is devretme — YOK
| Alan | Icerik |
|---|---|
| Mevcut durum | Filo sozlesmesi ve durum makinesi var (`tools/fleet.py:13,38-43,67-90`) ama beyanli gap'ler: `real_worker_execution`, `remote_federation`, `controller_handoff_real` (`tools/fleet.py:6`). Gercek devretme kodu yok. |
| Not | Bu gece yapilan "ayri Devin oturumuna review yaptirma" bir SISTEM ozelligi degil, operatorun (ajanin) elle kullandigi platform aracidir; kriteri karsilamaz. |
| Oneri | D-128 kapsaminda; once D-119 saglayici katmani. |
| Efor | Buyuk `[ESTIMATED]` |

### 9. Platform uyumluluk sertifikasi — KAPSAM DISI
Tek kisilik, yerel (127.0.0.1) calisan, musteri verisi islemeyen bir proje; SOC 2 / ISO 27001 turu sertifika hedefi ve denetcisi yok. `superagent/03_security_governance/owasp_llm_top10_mapping.md` bir oz-esleme belgesidir, sertifika DEGILDIR. Urun dagitilirsa yeniden degerlendirilir.

### 10. Oturumlar arasi izolasyon — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Journal yolu repo disina cikamaz: `tools/office_stream.py:25-29`. Oturum basina worktree/dal ADI sozlesmesi: `tools/fleet.py:21-32`. Bellek kaydinda `host_session` alani: `tools/memory_recall.py:20,62`. Onceki oturumun `SESSION_ONLY` blogu yeni oturuma enjekte edilmez: `tools/memory.py:37-41,74-77`. |
| Eksik | Gercek worktree olusturma yok (`git_worktree_real` gap'i, `tools/fleet.py:6`). Surec/kullanici/dosya sistemi sandbox'i yok: tum ajanlar ayni OS kullanicisi ve ayni repo agaciyla calisir. |
| Risk | Iki ajan ayni anda ayni dosyaya yazabilir; birinin okudugunu digeri de okur. Bugun tek ajan kullanimi riski sinirliyor. |
| Oneri | D-128'de gercek `git worktree`; o zamana kadar "ayni anda tek BUILDER" kurali belgelensin. |
| Efor | Orta `[ESTIMATED]` |

### 11. Uzun sureli bellegin nerede tutuldugu — VAR
| Alan | Icerik |
|---|---|
| Mevcut durum | Kalici dersler: `MEMORY.md` (yol `tools/memory.py:7`), provenance kapisi :44,:84-85 (kaynaksiz kayit BLOCKED), dogrulanmamis kayit ayri dosyada :69-71. Geri cagirma indeksi: yerel SQLite, sema `tools/memory_recall.py:17-21`, gecersizlestirme silmeden :65. Hepsi kullanicinin makinesinde; buluta gitmez. Skill olcum durumu: `SKILL_REGISTRY.md:12-16`. |
| Risk | Geri cagirma veritabaninin VARSAYILAN yolu OS gecici dizinidir (`tools/memory_recall.py:36-37`); gecici dizin temizlenirse indeks kaybolur (`MEMORY_RECALL_DB` ile degistirilebilir). Oturumlar/makineler arasi esitleme yok (:218). |
| Oneri | Varsayilan yolu `%LOCALAPPDATA%\agent_os\` altina almak (donmus modul -> ayri karar). |
| Efor | Kucuk `[ESTIMATED]` |

### 12. Calisan ajani durdurma mekanizmasi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Alt surec zaman asimi: `tools/office_control.py:13` (`TIMEOUT=120`), :43-47, asimda 504 :80,:87,:99. Toplu iste ilk FAIL'de durma: `tools/office_dispatch.py:78-82`. Ajan dongusunde butce asiminda durma: `tools/budget.py:35-45`, cagri yeri `tools/agent_loop.py:146,156-157`. Onayda duraklatma ≠ iptal: `tools/approvals.py:121,112`. |
| Eksik | Kullanicinin CALISAN bir isi durdurabilecegi komut/niyet yok: `INTENTS` listesinde `stop/cancel` yok (`tools/office_control.py:21`). Tum servisleri kapatan komut yalniz D-145'te (PR #4, merge edilmedi). Sonuc taksonomisinde "iptal edildi" durumu yok. |
| Risk | Yanlis baslatilan is ancak zaman asimina kadar (120 sn) ya da sureci elle oldurerek durur; LLM donguleri eklendiginde bu yetersiz. |
| Oneri | **D-146**: dosya tabanli kill-switch (`STOP` isareti her adim oncesi okunur) + `cancelled` sonucu; kontrol duzlemine `stop` niyeti D-126'da. |
| Efor | Kucuk `[ESTIMATED]` |

### 13. Dayanikli yurutme (checkpoint / retry / resume) — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Tek dosyalik JSON checkpoint: `tools/approvals.py:91,95,112`; duraklat/devam: :121,:128; tamamlanmis adim tekrar kosmaz (idempotent): `tools/agent_loop.py:139-145` (varsayilan KAPALI :139). Tek seferlik retry, yalniz 429/504: `tools/agent_runner.py:110-118`. |
| Eksik | Genel retry politikasi yok (bekleme, katsayi, tavan, jitter, yeniden denenmeyecek hata siniflari). Checkpoint gecmisi yok (tek dosya, ustune yazilir; ust checkpoint baglantisi yok). Kontrol duzlemi niyetleri cokme sonrasi devam edemez. |
| Risk | Ag hatasinda ya hic denenmez ya da (ileride) kontrolsuz denenir; cokmede is bastan baslar. INC-05 (`tools/incident_log.py:18`) tam bu sinif. |
| Oneri | **D-147**: stdlib `retry_policy` modulu + `sqlite3` checkpoint tablosu (`checkpoints` + `writes`, ust checkpoint kimligi). Dis desenler D-144'te dogrulanacak (`UNVERIFIED`). |
| Efor | Orta `[ESTIMATED]` |

### 14. Sayiyla belirtilmis azami calisma suresi — KISMI
| Alan | Icerik |
|---|---|
| Mevcut durum | Ajan dongusu: `max_steps=15, max_tokens=200000, max_seconds=120` (`tools/budget.py:11`), sifir/negatif limit reddi :12. Kontrol niyeti 120 sn (`tools/office_control.py:13`); filo git cagrisi 30 sn (`tools/fleet.py:35`); model HTTP cagrisi 60 sn (`tools/agent_runner.py:114`). |
| Eksik | Oturum/is duzeyinde tek bir azami sure yok; limitler modullere dagilmis ve tek yerden okunmuyor. Limite ulasan is kismi sonucu teslim etmeden kesilir. Arac cagrisi ve maliyet limiti yok. |
| Risk | LLM saglayicisi baglandiginda harcama ve sure tavani olmayan dongu. |
| Oneri | **D-146** (12 ile birlikte): tek `UsageLimits` (istek, arac cagrisi, token, maliyet, sure) + sonuc taksonomisi `completed / timeout / max_steps / error / cancelled` + limite ulasinca TEK zorunlu son tur. |
| Efor | Kucuk `[ESTIMATED]` |

## Iyilestirme sirasi (kullanici onceligi: 12, 14, 13, 3, 5)
| Karar | Kriter | Icerik | Guvenlik-kritik mi | Durum |
|---|---|---|---|---|
| D-146 RUN_CONTROL | 12 + 14 | yeni stdlib modul: kullanim limitleri, sonuc taksonomisi, kill-switch, son tur | Hayir (yeni, bagimsiz modul; kontrol duzlemine BAGLANMAZ). Baglama D-126'da ve o guvenlik-kritiktir | planlandi |
| D-147 DURABLE_EXEC | 13 | `retry_policy` + sqlite checkpoint/resume | Hayir (ayni gerekce) | planlandi |
| D-148 TELEMETRY | 3 + 5 | journal sema v2 (geriye uyumlu) + OTLP/JSON disa aktarim | `office_stream.py` degisirse EVET; yalniz yeni disa aktarici modulse hayir | planlandi |
| — | 1 | niyet kademesi + egress zorlamasi | EVET | D-126 icinde |
| — | 2, 6 | MCP / A2A | — | once tasarim notu |

Her karar ayri dal + PR + CI ister. CI (`verify.yml`) D-139 ile gelir ve D-139 guvenlik-kritik oldugu icin kullanici merge edene kadar `master`'da CI YOKTUR; bu kararlar o zamana kadar D-139 dalina dayali (stacked) PR olarak acilir.

## Sinirlar
- Bu belge kod degistirmez. Puanlar `master` icindir; acik PR'lar merge edilince 1, 7, 12 yeniden puanlanmali.
- Hicbir kriter gercek bir LLM oturumunda ya da gercek Windows masaustunde olculmedi.
- "VAR" yalniz 1 kriterdedir; "KISMI"lerin ortak nedeni: mekanizma var ama tek yerden zorlanmiyor ya da kullanicinin elinde bir kumanda yok.
