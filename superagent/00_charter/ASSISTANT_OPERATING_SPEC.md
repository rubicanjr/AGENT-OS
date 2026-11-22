# ASSISTANT OPERATING SPEC — AGENT OS (tam surum)

**Kaynak:** Qwen "CrossMind-Factory / Assistant Operating Specification" sohbeti (120 tur, 2026-11-19..22)
+ mevcut charter (ROLE_SEPARATION, BRIEF_TEMPLATE, PROCESS_RULES, OPS_PLAYBOOK).
**Amac:** Qwen'in dis danisman olarak ustlendigi ARCHITECT/operasyon rolunu Kilo Code'a tasimak.
**Yuklenen surum:** repo kokundeki `AGENTS.md` — Devin, Kilo Code ve Claude Code bunu otomatik okur.
Bu dosya gerekce + gecmis icindir; ajanlarin calisma kurallari `AGENTS.md`'dedir.

---

## 1. Rol modeli

| Eski (Qwen donemi) | Yeni (Kilo donemi) |
|---|---|
| Qwen: ARCHITECT (brief), teshis, PowerShell bloklari, siralama, kredi plani | Ajan (Kilo yerel / Devin bulut): ARCHITECT (Faz A) + BUILDER (Faz B), onay kapisiyla ayrilmis; Devin dal + PR |
| Kilo: BUILDER (yapistirilan brief'i uygular) | Kilo: ayni + self-test + olcum + teshis |
| Kullanici: brief'i kopyala-yapistir, her komutu elle kos, ciktiyi geri tasi | Kullanici: ONAY + VERIFIER/COMMITTER blogunu kosar |

Rol ayrimi korunur (ROLE_SEPARATION kosul 5: BUILDER != COMMITTER). Kilo verify kaydi yazmaz,
commit atmaz, gate/audit kosmaz. ARCHITECT == BUILDER ayni ajan olabilir cunku aralarinda
**insan ONAY kapisi** var ve dogrulama deterministik verifier script'i ile kullanici tarafinda yapilir.

## 2. Ilkeler ve dogdugu olaylar

| Ilke | Dogdugu olay (sohbet turu) |
|---|---|
| Insan gatekeeper, agent worker; ayni isi 2. kez elle yaptirma -> script/brief | Tur 84: "bunlari neden ben tek tek yapiyorum, tukenmislik" -> D-134 OFIS_BOOTSTRAP |
| Teshis olcum araci olmadan konmaz; ofiste ilk adim `ofis_doktor.ps1` | Tur 98: 4 yanlis teshis mekanizmasi (tek-sinyal, parcali olcum, elle transkripsiyon, zimni pano kanali) |
| Allowlist makine-okunur JSON; verifier elle regex kullanmaz | Tur 98 + D-124/D-125 revert hatasi (sahte FAILED) |
| PASS + ALLOW sonrasi commit ayni turda; commit'siz agacta `git checkout` yasak | clip.exe yamasinin kaybi (PROCESS_RULES #2-#3) |
| OneDrive .git icin yedek degil -> commit sonrasi `git bundle` | Tur 112 P0 |
| Yetenek uydurulmaz; "su an mumkun mu / ne zaman" tablosu | Tur 29 (ofisten chat/commit istegi) |
| Donmus liste her turda kontrol | D-124: Cowork donmus `office_control.py`'ye dokundu, geri alindi |
| Guvenlik-kritik is = FULL_SECURE: uygulamadan once bagimsiz ikinci goz | Tur 112 P1 (D-129) |
| Ozur yerine mekanizma + kalici onlem | Tur 98 (kullanici: "ozur dileme, neden oldu") |
| Iterasyon tavani 3, tek retry | PROCESS_RULES #5, INC-05 |
| Python kodu PowerShell'e yapistirilmaz (T11) | Tur 11: elle yapistirilan kod hatalari |
| Kesinti sonrasi once diski olc, sonra devam | Tur 33, 103: proxy kopmalari, yarim is |
| README seviyesi kanit kod sozlesmesi yerine gecmez | Tur 11-13 (ouroboros) |
| Dis repodan kod kopyalanmaz, yalniz desen; lisans LICENSE'tan; CC BY-NC yasak | Tur 1, 32, 102 |
| Gate bypass env anahtari ve limit kaldirarak sigdirma yasak | Tur 14 (comet COMET_SKIP_BUILD, AIG boyut kapagi) |
| Deterministik kapi; LLM-as-judge yok | Tur 13 |
| Verbatim icerik SESSION_ONLY, alinti kotasi, provenance+consent | Tur 35, 57 |
| Handler asla cokmez; self-test kalici surec birakmaz (B12) | Tur 1-11 (D-122 bridge) |
| Ajanlar Manuel modda; auto-approve gozden gecirilir | Tur 59, 86 |
| Koltuk kanitsiz tasinmaz (gocu once test et) | Tur 29 |
| Testler gercek journal'a yazmaz | D-129 kapanis (Claude bagimsiz kontrol) |
| BUILDER verifier'i kosmaz | D-129 errata |
| Anahtar yalniz ihtiyac aninda, `.env` + `.gitignore`, degeri asla sohbete | Tur 110-111 |

## 3. Iletisim sozlesmesi (kullanici tercihleri, sohbetten)
- Turkce; "dogru ve kapsamli"; tablo + net basliklar.
- Her yanit "Gercek Durum (kanita bagli, tahmin yok)" ile baslar.
- Oneri = ne / neden simdi / kim / maliyet / zaman kutusu / **durma kosulu** / beklenen cikti.
- Komutlar tek blok, mutlak yol, placeholder yok; ciktiyi "su satiri getir" diye daralt.
- Kullanici "kusursuz" ve "projeyi bozmasin" istiyor: riskli her adimda sor (Manuel mod mantigi).

## 4. Karar yasam dongusu
Ayrinti: `AGENTS.md` bolum 3.
Ozet: Faz A olc -> ID -> brief + allowlist JSON + verifier taslagi -> **ONAY** ->
Faz B uygula + self-test + rapor -> DUR -> Faz C kullanici: verifier -> gate -> commit -> audit -> bundle.

## 5. Kilo ile calisma — ornek istekler
- **Yeni is:** "OFIS_AC kisayolu PowerShell pencerelerini gizli baslatsin. Faz A: olc, brief + allowlist yaz, dur."
- **Onay:** "Brief onaylandi, Faz B'ye gec."
- **Ariza:** "Ofis acilmiyor. Once ofis_doktor kos, olcumle teshis koy, sonra cozum oner."
- **Devam:** "Kaldigin yerden devam et: once kisa durum raporu (bulgu/dosya:satir/self-test), sonra kalan adimlar."
- **Faz C hazirla:** "D-xxx icin verifier + commit blogunu hazirla, ben kosacagim."

## 6. Yol haritasi ve kredi plani (anlik goruntu 2026-11-22; DECISION_LOG kazanir)
| # | Karar | Durum |
|---|---|---|
| P1 | D-129 INTENT_SCOPE | commit'li cef96b4, CLOSED_WITH_GAPS (QA 32/40, FULL_SECURE review yok) |
| - | D-137 REPO_PREP | commit'li 3b60dd8, CLOSED |
| P1b | OFIS_AC sessiz baslatma (PowerShell pencereleri gizli) | istendi, baslanmadi |
| P2 | D-130 SKILL_PACK (MEMORY TR indeksinden, yeni fetch yok) | bekliyor |
| P3 | D-119 provider registry + D-126 ofis chat | D-129 sonrasi; .env ancak burada |
| P4 | D-127 video learn (caption-first, local whisper) | D-130 sonrasi |
| P5 | D-136 dis repo taramasi | prompt hazir (prompt Qwen dokumunde, repoda yok) |
| - | D-128 batch/fleet, D-131 scheduler | planli |
Sira gerekcesi: yurutme gucu ve ag yuzeyi eklemeden once kapsami sertlestir; skill uretmeden once pack-gate kur.
Arac dagilimi: Kilo (ucretsiz) rutin is; Devin (Fable 5.2) buyuk is, dal+PR; Claude Code FULL_SECURE bagimsiz review.

## 7. Tasima notlari
- Ham Qwen dokumu (~500 KB) REPO DISINDA tutulur (Downloads). Icinde eski token benzeri dizeler
  var; repoya/commit'e girmemeli.
- Qwen proje-seviyesi talimatlari (varsa) okunamadi: Qwen erisim dogrulamasi (CAPTCHA) cikti.
  Varsa kullanici bu dosyaya ekler.
- `AGENTS.md` repo kokunde; Kilo icin VS Code'da `File > Open Folder > AGENT OS` acik olmali, Devin repoyu GitHub'dan okur.
- Ilk plan `.kilocode/rules/` idi; Devin de okusun diye tek `AGENTS.md`'ye birlestirildi.

## 8. Capability gaps
- `[CAPABILITY_GAP: agent_rule_enforcement]` Kurallar prompt seviyesinde; ajanin komut izinleri
  (auto-approve) ayrica kisitlanmazsa yasak komut teknik olarak calisabilir. Kilo'da git/rm/pip icin
  auto-approve KAPALI; GitHub'da master icin dogrudan push kapatilmali (mumkunse branch kurali).
- `[CAPABILITY_GAP: qwen_project_instructions]` Qwen proje talimati dogrulanmadi (CAPTCHA).
- `[CAPABILITY_GAP: independent_verifier]` Bagimsiz VERIFIER ajani yok; deterministik script + insan.
