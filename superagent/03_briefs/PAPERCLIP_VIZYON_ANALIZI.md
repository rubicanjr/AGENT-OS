# Paperclip vizyon analizi — AGENT OS hizalama belgesi

Kaynak: github.com/paperclipai/paperclip (MIT, Node.js+React; incelenen: master README + repo yapisi, 2026-12-02). UNVERIFIED notu: ic mimari yalniz README ve dizin yapisi duzeyinde incelendi; kod derinlemesine okunmadi. Operatorun yonu: "ben aslinda bu yapida bir AGENT OS istiyorum".

## Paperclip ne?

Ajanlari "sirket" gibi yoneten orkestrasyon uygulamasi. Dort sutun: (1) Agentic Task Manager — niyet bildir, ajan calissin, insan ciktiyi dogrulasin; (2) Org Chart — insan+ajan karisik hiyerarsi, rol/izin/sinir, scoped secrets; (3) Agent Employee Training — Skill Studio, evals, performans review, skill surumleme; (4) Agentic OS — cross-provider runtime, sandbox, RBAC, maliyet kontrolu, trace. Anahtar sozlesme: "If it can receive a heartbeat, it's hired" — her runtime'i tek kabulleniş sozlesmesiyle ise alir. Hedef yonetimi: "manage business goals, not pull requests" — goal→project→task hizalamasi; butce esikleri; heartbeat ile uyanma; onay asamalari konfigurasyona bagli.

## Objektif bulgu: AGENT OS zaten bunu kismen icat etmisti

| Paperclip kavrami | AGENT OS karsiligi | Durum |
|---|---|---|
| Org chart / roller | ROLES + masa duzeni (BUILDER/VERIFIER/ARCHITECT) | var, ilkel |
| Heartbeat | fleet heartbeat mesaji (tek yon: isci→koordinator) | yari — uyanma yonu yok |
| Approval gates | insan gatekeeper + ci_gate + bagimsiz review | var, paperclip'ten SIkI (bu iyi) |
| Evals / skill studio | eval_contract, eval_runner, superagent/05_skills | tohum var |
| Task threads | office_events journal (append-only) | temel var, thread gorunumu yok |
| Maliyet kontrolu | ACU takibi elle/rapor satiri | YOK |
| Goal alignment | karar (D-NNN) → task; ust hedef katmani | YOK |
| BYO-agent adaptoru | worker adapter | YOK (d-195 PR'inda tasarlaniyor) |
| 24/7 otonomi + insan denetimi | otonom mod D-139 + durdurma kosullari | var, farkli dengede |

## Fark ve catisma noktalari (durust degerlendirme)

1. **Teknoloji:** Paperclip Node+React+DB sunucu, cok-org SaaS olcegi. AGENT OS stdlib-only Python, paket YOK, Windows masaustu, tek operator. Kod alinamaz (§8 zaten yasak); mimari desenler stdlib ile yeniden yazilir.
2. **Denge:** Paperclip otonomi-olcegi icin, AGENT OS dogrulanabilirlik icin optimize. Paperclip'in "konfigure edilebilir onay asamalari" AGENT OS'un deterministik fail-closed kapilariyla catisir — kapilar konfigurasyona baglanmamali; bu fark KORUNMALI.
3. **Vizyon farki:** Paperclip "PR degil hedef yonet" der. AGENT OS'un dogrulama zinciri PR merkezlidir — bu celismez; hedef katmani PR zincirinin USTUNE oturur, yerine gecmez.

## Alinacak desenler (oncelik sirasiyla, her biri ayri D-NNN)

1. **Heartbeat sozlesmesi (isci adaptoru icin):** "heartbeat alabilen ise alinir" — runtime-agnostik minimal sozlesme. d-195 worker adapter tasarımı bunu baz almali: tek giris noktasi, kimlik+deneme+gorev baglari D-197 accept() sozlesmesine oturur. EN YUKSEK DEGER — eksik parcanin tasarim ilkelerini hazir veriyor.
2. **Hedef katmani:** goal -> karar(D-NNN) -> task hizalama zinciri; ofiste hedef gorunumu. 3D ofis zaten "sirket" metaforuna evrilebilir: masa=calisan, kat=birim, hedefler duvar panosu.
3. **Maliyet ledger'i:** karar basina ACU/token harcamasi append-only journal'a; esik uyarisi. AGENT OS'ta hic yok, paperclip'in en olgun pratigi.
4. **Task thread gorunumu:** journal zaten append-only; gorev bazli konusma/kanit/bloke gorunumu bridge'den servis edilir.
5. **Eval/performans review dongusu:** mevcut eval tohumu + inceleyici sinav hatti (M/P/Q setleri) zaten bu yonde; paperclip'in "saved test inputs, skill version history" pratikleri eval_contract'a esin olabilir.

## Alinmayacaklar

- Konfigure edilebilir onay asamalari (deterministik kapilari gevsetir).
- Cok-org/SaaS olcegi (tek operator; yagni).
- Node/React yigini (stdlib-only ilkesi; office3d zaten var).
- Kod kopyalama (§8).

## Yol haritasi onerisi

Mevcut acik PR'lar (#41-44, #46) merge'lendikten sonra sirasiyla: (a) d-195 isci adaptoru heartbeat sozlesmesiyle tamamlanir — ofisin "calisan ise alma" yetenegi; (b) maliyet ledger'i — kucuk, bagimsiz; (c) hedef katmani + ofis evrimi; (d) thread gorunumu. Her biri kendi kirmizi-yesil dongusunde, AGENT OS disipliniyle.

## Durust sinir

Bu belge vizyon hizalamasidir; hicbir satir kod yazilmadi, yazilmayacak — her adim kendi karar dongusunde insan onayindan gecer. Paperclip'in ic kalitesi (test orani, guvenlik durumu) olculmedi — 119k yildiz populerlik kanitidir, dogruluk kaniti degil.
