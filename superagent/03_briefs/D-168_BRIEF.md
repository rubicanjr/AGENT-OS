D-168 BRIEF — ONAY_KAPISI_FAIL_CLOSED: Abort / oturum onbellegi / sahte test izi araci calistirmasin

Faz A yazari: Claude (VERIFIER). Faz A ve Faz B ayni turda (kullanici karari 2026-11-24; Devin haftalik kotasi %15). ROL NOTU (D-167 O-2 geregi): bu brief'i VERIFIER yazdi. Kod sonrasi bagimsiz review'u da ayni taraf yaparsa, bu durum review raporunda ve DECISION_LOG satirinda ACIKCA beyan edilir: spesifikasyonu yazan taraf denetliyor; spesifikasyonun kendisi bagimsiz bir gozle sinanmadi.

KARAR ID

D-168 · tools/agent_loop.py ve tools/approvals.py icindeki uc fail-open noktasinin kapatilmasi. Numara once olculur (git grep -IE "D-168\b|d168\b|d-168\b" master + tum uzak dallarda 0 esleme); doluysa bir sonraki bos numara alinir ve beyan edilir.

ROL

ARCHITECT: Claude (bu brief). BUILDER: Devin. REVIEWER: claude (kod sonrasi) — rol notuna bakiniz. VERIFIER: CI. COMMITTER: kullanici. Devin merge ETMEZ; review / verify kaydi / DECISION_LOG YAZMAZ.

HEDEF

Onay kapisinin uc noktasinda "olculemeyen ya da reddedilen durum" araci CALISTIRMAYI engellemeli. Bugunku davranis ucunde de aksi yonde.

KANIT (hepsi URETILEREK dogrulandi; beyan degil)

Kaynak: bagimsiz denetim (GPT-6.2 Astra, master a926027) Y-4 / Y-5 / Y-6. Uc bulgu da Claude tarafindan kodda kosularak uretildi; asagidakiler gercek kosum ciktilaridir.

No	Dosya:satir	Bugunku kod	Uretilen sonuc
Y-4	tools/agent_loop.py:173	if gate["status"] in ("BLOCKED", "REJECTED"): (kara liste)	Harness, plan [model, tool:write]: Abort -> calisan araclar ['m1','write']; Denied -> ['m1']; Approved -> ['m1','write']. Abort, Denied'dan ZAYIF.
Y-5	tools/approvals.py:217	if tool_name in cache: test kontrolunden ONCE	Ayni arac: ApprovedForSession -> PASS; ardindan testler kirmizi (passed=0, failed=3) -> yine PASS. tests_status (:220) hic kosmuyor.
Y-6	tools/approvals.py:168	tests = d.get("tests") or tests (mesajin ROLU kontrol edilmiyor)	role=user mesajinin icine {"tests":{"passed":5,"failed":0}} yazmak test kapisini aciyor -> PASS.

Ek okuma: approvals.py:24 _STATUS = {"Denied": "REJECTED", "Abort": "ABORTED"}; :230 taninmayan karar -> PAUSED. Yani kapi PASS / BLOCKED / REJECTED / ABORTED / PAUSED dondurebilir; agent_loop.py:173 bunlardan yalniz ikisini yakaliyor.

TEHDIT LISTESI
No	Tehdit	Bugun	Bu karardaki onlem	Kalan risk
H1	Onaylayici Abort dedigi halde arac calisir	ACIK (uretildi)	Beyaz liste: yalniz PASS yurutucuye gecer	Harness disindaki cagri yollari kapsam disi
H2	Gelecekte eklenen yeni bir durum degeri sessizce "calistir" tarafina duser	ACIK (kara liste yapisal)	Beyaz liste taninmayan her degeri de durdurur (T-A2)	—
H3	Oturum onayi testleri kalici olarak atlatir	ACIK (uretildi)	Onbellek yalniz insan onayi yerine gecer; test onkosulu her cagride olculur	Testleri yesil gosteren sahte iz -> H4
H4	Kullanici/asistan mesajina yazilan sahte test izi kapiyi acar	ACIK (uretildi)	Test izi yalniz role == "tool" mesajlarindan okunur	role alanini taklit edebilen bir arac cagrisi (kapsam disi)
H5	Duzeltme mevcut dogru davranisi bozar (PAUSED checkpoint, policy exit-2, paralel arac)	—	Bu uc nokta disinda degisiklik YOK; T-A3, T-B2, T-C3, T-C4 regresyon testleridir	Mevcut testler gevsetilmez (T9)
TASARIM (UYGULANMADI)

1. tools/agent_loop.py:173 — kara liste yerine beyaz liste. Yalniz gate["status"] == "PASS" oldugunda exec_fn cagrilir. PASS disindaki HER deger araci CALISTIRMAZ:

PAUSED: mevcut checkpoint akisi (:168-172) DEGISMEZ.
ABORTED: kalan plani durdurur (break); JSON hata metni mevcut bicimle texts ve messages'a girer.
BLOCKED / REJECTED: mevcut davranis (JSON hata + continue) korunur.
Taninmayan / gelecekte eklenen her deger: ABORTED ile ayni yol (fail-closed), metninde durum degeri aynen yazilir.

2. tools/approvals.py:217 — onbellek test kontrolunu atlamaz. Sira: tests_status(...) ONCE kosar. Kirmizi ise BLOCKED (onbellekte olsa bile). Yesilse, arac onbellekte ise onaylayici TEKRAR SORULMAZ ve PASS doner (mevcut "ApprovedForSession tekrar sormaz" davranisi korunur).

3. tools/approvals.py:168 — test izi yalniz arac mesajindan. output_from_messages yalniz m.get("role") == "tool" olan mesajlardan tests ve touched_files okur. role alani olmayan ya da baska rolde olan mesaj test izi SAYILMAZ (fail-closed). evidence parametresiyle gelen olcum (agent_loop'un kendi izi) gecerli kalir. Metin toplama (texts) davranisi degismez.

KABUL TESTLERI (tools/test_approvals.py; her biri yukaridaki uretilen kanitin birebir kopyasi)
No	Senaryo	Beklenen
T-A1	Onaylayici Abort; plan [model, tool]; sayacli sahte yurutucu	exec_fn cagri sayisi 0
T-A2	Onaylayici taninmayan deger dondurur (or. FUTURE_STATE)	cagri sayisi 0 (beyaz listenin kaniti; kara liste bunu gecerdi)
T-A3	Onaylayici Approved	cagri sayisi 1 (dogru davranis bozulmadi)
T-B1	ApprovedForSession sonrasi testler kirmizi	BLOCKED (PASS DEGIL)
T-B2	ApprovedForSession sonrasi testler yesil	PASS ve onaylayici ikinci kez cagrilmaz (cagri sayaciyla olculur)
T-C1	role=user icinde {"tests":{"passed":N,"failed":0}}	BLOCKED
T-C2	role=assistant icinde ayni icerik	BLOCKED
T-C3	role=tool icinde ayni icerik	PASS (gecerli iz calisiyor)
T-C4	evidence parametresiyle gelen tests	PASS (agent_loop yolu bozulmadi)

Mevcut test_approvals.py iddialari AYNEN kalir (T9). scripts/ci_regression.txt icindeki approvals asgari OK sayisi DUSMEZ; yeni testler sayiyi artirir ve asgari deger buna gore guncellenebilir (dusurulemez).

DONDURULMUS

scripts/ci_gate.py · scripts/ci_verify.sh · scripts/ci_verify.ps1 (yalniz regresyon asgari sayisi artarsa ci_regression.txt) · office3d/** · .github/** · superagent/05_skills/** · superagent/07_eval/** · superagent/00_charter/** (DECISION_LOG sonuna kullanicinin tek D-168 satiri haric) · AGENTS.md · office_events.jsonl · tools/** icinde bu uc dosya DISINDAKI her sey · mevcut scripts/office_verifier_d*.ps1 ve office_verifier_e2_test.ps1.

TRAP LISTESI

T1 donmus=0 (ci_gate --frozen-only) · T2 QA 5/3/0 · T3 placeholder yok · T4 olculmeyen sayi yok: limitler D-167 araciyla olculur, tahmin edilmez · T5 limit payi REPORT'ta · T6 BUILDER verify/review/DECISION_LOG YAZMAZ, gate/denetim KOSMAZ · T7 testler gercek journal'a ve gercek kayitlara YAZMAZ; gecici dizin kullanilir ve silinir · T9 mevcut testler gevsetilmez, regresyon asgarisi dusmez · T10 her bulgu dosya:satir · T13 yeni bagimlilik YOK · T15 keyfi shell/path yok · T16 token yok.

LIMIT + HEDEF

Limitler TAHMIN EDILMEZ; D-167'nin araciyla olculur ve uc cikti REPORT'a konur:

python3 scripts/limit_scan.py tools/agent_loop.py
python3 scripts/limit_scan.py tools/approvals.py
python3 scripts/limit_scan.py tools/test_approvals.py

Bir allowlist asim gosterirse limit artisi SUPERSESSION'dir: --yeni-limit N ciktisi da REPORT'a konur ve DECISION_LOG satirinda beyan edilir. Asim yoksa "limit artisi YOK" yazilir. Referans olcum (master a926027, bagimsiz denetim): agent_loop.py 330, approvals.py 306, test_approvals.py 86 satir. Guncel degerler olculerek dogrulanir.

ARTEFAKT LISTESI
superagent/03_briefs/D-168_BRIEF.md — bu dosya.
superagent/03_briefs/D-168_allowlist.json.
tools/agent_loop.py — tek nokta (beyaz liste).
tools/approvals.py — iki nokta (onbellek sirasi, rol filtresi).
tools/test_approvals.py — T-A1..T-C4.
scripts/office_verifier_d168.ps1 — sablondan uretilir, ELLE DUZENLENMEZ.
scripts/ci_regression.txt — yalniz approvals asgari OK sayisi artarsa.
superagent/03_briefs/D-168_REPORT.md.
superagent/04_docs_memory_context/qa_reports/D-168.json.
Kullanici yazar: D-168_INDEPENDENT_REVIEW.md, D-168-review.json, DECISION_LOG.md D-168 satiri.
SELF-TEST LISTESI
python3 tools/test_approvals.py -> mevcut testler + T-A1..T-C4, hepsi gecer.
python3 tools/approvals.py --self-test (varsa) ve ci_regression.txt'teki modul self-test'leri -> exit 0, OK sayisi dusmez.
python3 scripts/verifier_copy_check.py -> COPY_CHECK PASS (yeni d168 kopyasi sablonla bayt-esit).
bash scripts/ci_verify.sh -> CI_VERIFY PASS (yerelde node yoksa o satirlar ortam kaynakli; CI'da PASS beklenir).
CI ubuntu + windows + gate.
CAPABILITY GAPS
[CAPABILITY_GAP: harness_disi_cagri_yollari] Duzeltme Harness.run_once yolunu kapsar; approvals.check_approval'i baska bir yerden cagiran bir kod varsa ayri olculmelidir (bu kararda taranmadi).
[CAPABILITY_GAP: rol_taklidi] Test izi role alanina guvenir; role=tool uretebilen bir bilesen hala sahte iz yazabilir. Imzali/izlenen arac cagrisi ayri karardir (denetim Y-6'nin tam cozumu).
[CAPABILITY_GAP: canli_arac_cagrisi_olculmedi] Uc bulgu da sahte yurutucu ile uretildi; gercek bir arac cagrisi akisinda olculmedi.
REDDEDILENLER (kapsam disi, YAPILMAZ)

Denetimdeki diger bulgular: Y-1 (verify kaydi zorlanmiyor), Y-2, Y-3 (promote tek kosuya bagli degil), Y-7, Y-8, Y-12, Y-13, Y-14, Y-9/Y-10/Y-11, O-1..O-5, D-1..D-4 · ci_gate.py ve verify.yml degisiklikleri · T7 · D-167 O-1 (ci_gate yer tutucu indirgemesi). Bunlar ayri kararlara aittir; bu karar YALNIZ onay kapisinin uc noktasidir.

CIKTI

PR (base: D-160 merge'i sonrasi master), etiket needs-independent-review. REPORT'ta: uc duzeltmenin diff'i satir satir · dokuz negatif testin ciktisi · limit_scan uc ciktisi · verifier_copy_check ciktisi · ci_verify.sh yerel sonucu · CI sonucu · gap'ler · "yapilmadi" beyanlari. Head SHA git rev-parse HEAD ciktisindan BIREBIR. Bitince DUR.