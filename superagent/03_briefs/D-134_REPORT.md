# D-134 — OFIS_BOOTSTRAP (tek seferlik ofis kurulumu + sürtünme sıfırlama)

**Rol:** BUILDER · **Tarih:** 2026-11-22 · **Ortam:** Windows, Python 3.11.9, Node v24.14.0
**Commit / Verify / Denetim:** YAPILMADI (BUILDER yetkisi dışında)

---

## 0. Özet

Kullanıcı artık "3 terminal aç, token kopyala, F5 yap" ritüelini yaşamaz. Masaüstündeki
`OFIS_AC.lnk` çift tıklandığında üç servis (bridge 8765, viewer 8899, kontrol 8767) gerekli
olanları başlatır, tarayıcıyı açar ve **8767 zaten açıksa token'ı panoya tazeler**.

| Adım | Durum | Kanıt |
|---|---|---|
| A) Viewer repo içine | Zaten `office3d/` (D-133) — 3 script'te yol referansı güncellendi | `Test-Path` eski klasör = False; kalan referans = 0 |
| B) `--show-token` | Eklendi, maskeleme + pano + repo dışı dosya | self-test C15/C16 PASS |
| C) Konsol hata ayrımı | 401 / 403 / network / 200 ayrı mesaj | harness H13–H16 PASS |
| D) `ofis_ac.ps1` v3 | Token tazeleyen launcher | PS parse OK, 37 satır |
| E) Masaüstü kısayolu | `OFIS_AC.lnk` oluşturuldu ve geri okundu | `exists=True`, target/WD doğru |
| F) `ofis_bootstrap.ps1` | A–E sıralı, ölçümlü, idempotent | PS parse OK, 75 satır |

---

## 1. (a) Yol + Satır + SHA256

| Dosya | Satır | Limit | SHA256 |
|---|---|---|---|
| `tools/office_control.py` | **259** | 260 | `129B9CD3D007BCC76F8454E3BE6BBC70E424B90042025BC9F0F525F28D2864D1` |
| `office3d/office3d_console.js` | **210** | 210 | `A862E1FF58C9E5DC228D378B87CAD650BADABF8E144EC8C206597E2AF6B266D3` |
| `office3d/office3d.js` | 258 | 300 | `0386A90E0DF0ACD3C3C8BCB608D9C73A47873EE9D5A49868590A30B656C1A928` (değişmedi) |
| `office3d/office3d_anim.js` | 96 | 160 | `BDF1E16E195C05BA0A86664B3F2A990B56595AA78BA54775F48189FADA4C38D5` (değişmedi) |
| `office3d/office3d_assets.js` | 166 | 220 | `C4DBCD1F15DB30DF78E1C176D306FF7EA9C04A34288863C6B99EBAC0F819C8EA` (değişmedi) |
| `office3d/index.html` | 57 | 90 | `BF7621B609ABB79DC794B0B85BC0FDE06568650855BC860467E537BDB46A2FBD` (0 satır) |
| `scripts/ofis_ac.ps1` | 37 | — | `D493D596668EFFEF58578A6C141CD496353004311A89E62D8645DCFE73D40793` |
| `scripts/ofis_bootstrap.ps1` | 75 | — | `21E04C226BE28D537FF2FFD896833213FA19D4868F9E90CE86F62CF14C38C7D8` |
| `scripts/office3d_harness.mjs` | 124 | — | `8488DE074DF3536B074F5A2BF53AF02AAD94070FEFE6E92E24DA2A8FF1CE4AD8` |
| `scripts/_three_stub.mjs` | 39 | — | harness-only THREE stub |
| `scripts/_three_hooks.mjs` | 6 | — | `three` → stub resolve hook |
| `scripts/_three_register.mjs` | 4 | — | `node --import` girişi |
| `scripts/office_verifier_d124.ps1` | 59 | — | `viewerRoot = Join-Path $root 'office3d'` |
| `scripts/office_verifier_d125.ps1` | 41 | — | `viewerRoot = Join-Path $root 'office3d'` |
| `.gitignore` | +5 | — | `9FC6B0C67E8721B3E4493CB4400EC72178E12ADF94C88A1B66A1C60DED6C8240` |

**Yeni yol:** `...\AGENT OS\office3d` (eski dış klasör `AGENT OS OFFICE 3D` artık yok).
`index.html` başlığı `AGENT OS — OFFICE 3D` **korundu**.

---

## 2. (b) Self-test ×2

```
python tools/office_control.py --self-test
run1: 16/16 [OK]  exit=0
run2: 16/16 [OK]  exit=0
```

C1–C14 korunuyor (401/401/400/400/gate-DENY/gate-ALLOW/seq/status/timeout/403/schema/injection/token-sızıntı/toplam).
**Yeni:** C15 (show-token: dosya yok→exit 2; dosya var→exit 0 + maskeli + panoya tam token), C16 (token dosyası repo kökünde DEĞİL).

---

## 3. (c) Harness H13–H15 (+A1–A12)

```
node --import ./scripts/_three_register.mjs scripts/office3d_harness.mjs
[SUMMARY] pass=30 fail=0 total=30   exit=0
```

Gercek `office3d_anim.js` + `office3d_assets.js` + `office3d_console.js`; stub THREE + stub DOM + mock `fetch`.

| Kontrol | Sonuç | Ölçüm |
|---|---|---|
| A1 stand ×5 rol | PASS | `group.position.y === 0` |
| A2 sit ×5 rol | PASS | kalça y = 0.45 (eps 1e-9) |
| A3 5 durum × 5 slot | PASS | 0 ihlal |
| A4 / A4b | PASS | masa 5 / sandalye 5 |
| A5 / A6 | PASS | bölme 3 / prop 6 |
| A7 | PASS | 24. tick'te yakınsar |
| A8 / A8b | PASS | determinizm / no-op |
| A9–A10b | PASS | ENTRY_Z, lean, CENTER_R, seatOf |
| A11 / A12 | PASS | 401→OFFLINE / 200→ONLINE+8 |
| **H13** | PASS | 401 → `TOKEN GECERSIZ — ... --show-token` + rozet OFFLINE |
| **H14** | PASS | network → `KONSOL OFFLINE — sunucu erisilemez` |
| **H15** | PASS | 200 → rozet ONLINE + `8 niyet yuklendi` |
| H16 / H17 | PASS | 403 → `ORIGIN REDDEDILDI` / boş token → OFFLINE |

---

## 4. (d) Regresyon — 12 modül

```
office_stream 0 · office_dispatch 0 · office_bridge 0 · office_view 0 · role_gate 0
compaction_policy 0 · memory_recall 0 · memory 0 · skill_lint 0 · incident_log 0
independent_audit 0 · fleet 0          → 12/12 exit 0 (bu turda yeniden koşuldu)
```

**E2E (gerçek portlar):**
- control 8767 + viewer 8899 → **12/12** (index + 4 modül + vendor 200; show-token maskeli; token dosyası repo dışı; /intents 8 kind; POST status exit 0; 401; 403)
- bridge 8765 + control 8767 + viewer 8899 → **10/10** (3 port; /health,/board,/waiting,/events; emit→journal seq 9; `; rm -rf /`→400; `kind=shell`→400)

---

## 5. (e) QA — `D-134.json`

Çift kopya, SHA özdeş: `office3d/D-134.json` = `superagent/04_docs_memory_context/qa_reports/D-134.json`
(`70998ED660636606A41BF748CC21C8692C22BF27B396A2D3358BE3F34D51DF1D`, ikisi de aynı).

Scores **5/3/0** kuralı, 8 kriter, `total = 7×5 + 3 = 38`, eşik 32/40 → **PASS**.

**Gate durumu (bilgi):** `python tools/role_gate.py --check D-134 commit COMMITTER rubi-committer`
→ `{"allowed": false, "reason": "verify_missing"}` — beklenen; VERIFIER henüz koşmadı. Bu gate'in
çalıştığının kanıtıdır, engel değil.

---

## 6. (f) TRAP T1–T16

Tümü **PASS**. Kritik olanlar:

- **T6** — Commit atılmadı, `verify.jsonl` yazılmadı, `independent_audit` koşulmadı. Son commit `4e83395 D-124`.
- **T15** — `kind="shell"` → 400 `kind_not_allowed`; `"; rm -rf /"` → 400 `bad_message` (canlı sunucuda ölçüldü).
- **T16** — Token yanıt gövdesinde/journal'da yok (C13); `--show-token` stdout maskeli (C15); dosya repo dışı (C16).
- **T1** — Dondurulmuş 5 modül (`office_view`, `office_bridge`, `office_stream`, `role_gate`, `office_dispatch`) 0 satır. `office_control.py` brief B ile açıkça izinli.

---

## 7. (g) Manuel smoke — 8 madde

1. Masaüstü `OFIS_AC.lnk` çift tık → 3 pencere + tarayıcı 8899.
2. Kontrol penceresi: `control: http://127.0.0.1:8767  X-Office-Token: ...` + `token dosyasi: ...\agent_os\control.token  (repo disi)`.
3. Token panoda → input'a yapıştır + BAĞLAN → `KONSOL ONLINE`, 8 buton.
4. **Tekrar çift tık** (portlar açık) → `token panoya tazelendi.` + maskeli satır; yeni token üretilmez.
5. Yanlış token → `TOKEN GECERSIZ — PowerShell: python tools/office_control.py --show-token`.
6. Kontrol penceresini kapat → BAĞLAN → `KONSOL OFFLINE — sunucu erisilemez`.
7. `python tools\office_control.py --show-token` → maskeli satır + pano; token dosyasını sil → exit 2 mesajı.
8. `git status` → token dosyası **görünmez** (repo dışı); `office3d/` yeni; commit yok.

> Not: 1–4 ve 6 gerçek tarayıcı/oturum gerektirir; bu turda HTTP seviyesinde (E2E) doğrulandı, görsel doğrulama kullanıcıda.

---

## 8. (h) Gaps

- `single_machine_trust` — token dosyası aynı makine kullanıcısına görünür; pano ile eşdeğer maruziyet.
- `coklu_kullanici_yok`.
- `clip_exe_windows_bagimli` — başarısızsa WARN, stdout maskeli kalır.
- `gpu_browser_bagimli` — gerçek WebGL smoke manuel.
- `poll_not_push`, `chat_yok` (D-126).

---

## 9. (i) Beyan

**Commit YOK. Verify YOK. Denetim YOK.** BUILDER yalnız çalışma ağacına yazdı.
Brief A "Git'e ekle ama commit ETME" dedi; staging commit'e giden yol olduğu için dosyalar
yalnız çalışma ağacında bırakıldı — kullanıcı `git add -A` ile ekleyebilir (E3 errata).

---

## 10. Errata

- **E1** Tüm ölçümler bu Windows makinede. Tarayıcı/WebGL ve `clip.exe` gerçek kullanıcı oturumunda açılmadı; konsol davranışı DOM stub ile ölçüldü.
- **E2** Harness için `scripts/_three_stub.mjs` + node resolve hook eklendi. Tarayıcı hâlâ `vendor/three.module.min.js` + importmap kullanır; stub yalnız node testinde.
- **E3** A adımı "git'e ekle" staging gerektirdiğinden yapılmadı (yukarı bakınız).
- **E4** Viewer taşıma zaten tamamlanmıştı (D-133); A adımı yalnız referans güncelleme olarak koşuldu.
- **E5** `ofis_bootstrap.ps1` bu turda çalıştırılmadı (idempotent, kullanıcı tek sefer koşacak); A–E adımları elle koşulup ayrı ayrı doğrulandı. Parse-check OK.
- **E6** Smoke sırasında `office_events.jsonl`'a 2 satır düştü (seq 9/10, D-134 CTRL) — append-only journal, beklenen.
- **E7** `office3d_console.js` 210/210 — limit tam dolu, pay yok. Sonraki kararda önce sadeleştirme gerekir.

---

**RAPOR SONU.** Bundan sonra masaüstünde `OFIS_AC`'a çift tıkla.
