Gercek Durum (kanita bagli)

Delta: e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08..8166e45dcff1183a5475ba86cbda2844e7778d6b
Icerik (numstat ile olculdu): 70 adet scripts/office_verifier_d*.ps1 (+3 satir her biri), 1 satir
superagent/00_charter/DECISION_LOG.md, 71/1 superagent/03_briefs/D-235_allowlist.json.
scripts/ci_gate.py bu deltada DEGISMEDI (diff grep -c "^[+-]" = 0); tools/office_pilot.py ve
scripts/ci_regression.txt de bu deltada degismedi (numstat'ta yok — onceki turda girmisler).
Degisiklik ozu: PS 5.1'de stderr yazan python cagrisinin EAP=Stop altinda scripti oldurmesi
(NativeCommandError) tuzagi; sablon d139 + 70 kopyada cagri etrafinda gecici
$ErrorActionPreference='Continue' + sonra geri yukleme.
Sablon butunlugu: 70 kopya, D-NNN normalizasyonu sonrasi sablonla BAYT-ESIT (farkli: 0).
Review kaydi: reviewer=deepseek, builder=devin, reviewed_sha=2e22977 (HEAD'in atasi),
yuksek=0 orta=0 dusuk=3, report_sha256 rapor dosyasiyla esit (sha_ok True).
reviewed_sha != HEAD olmasi ve review sonrasi 70 verifier + allowlist degismis olmasi zincirin
tasarlanmis ara durumudur (bu tur delta review'un konusu); tek basina bulgu sayilmadi.

A) Tehdit listesi

| Tehdit | Yuzey (dosya:satir) | Mevcut onlem | Kalan risk |
|---|---|---|---|
| Kapi olcmeden yesil (self-test bos cikti) | scripts/office_verifier_d139.ps1:76-79 (ve 70 kopya) | stpass = (exit==0) and (stlen>0); cikti 2>&1 ile birlesik | ORTA: stderr metni artik "cikti" sayiliyor; exit 0 + yalniz stderr yazan modul test kosmadan PASS |
| Sablon pininin zayiflamasi | scripts/ci_gate.py:522 | D-NNN normalize edilmis bayt karsilastirmasi | DUSUK: sha256 pini YOK (brief "sha256 pini" diyor — beyan/kod uyusmazligi) |
| Kapi girdilerini PR'in yazmasi (allowlist) | superagent/03_briefs/D-235_allowlist.json:1-102 | gate BASE'den okur; korunan yol listesi BASE'den | Beyanli [CAPABILITY_GAP: ci_tanimi_pr_icinden]; bu delta 70 korunan dosyayi unfrozen'a ekliyor |
| Donmus dosyanin gorunmeden degismesi | scripts/office_verifier_d*.ps1 (70 dosya) | gate:522 bayt-esitlik muafiyeti; --no-renames, harf duyarli | DUSUK: muafiyet "sablondan sapma yok" kosuluna bagli, sapma korunan yol sayilir |
| Kayit butunlugu (review/verify) | qa_reports/D-235-review.json | G-1/G-2/G-3/G-6/G-8 + record_sha256 + reviewed_sha atalik | Beyanli [CAPABILITY_GAP: review_provenance] — tutarli sahtecilik mekanik engellenemez (pre-existing) |
| Kullanici makinesinde kod | tools/office_pilot.py (bu deltada degismedi) | kapsam disi | Bu delta yeni subprocess/token/egress yuzeyi EKLEMIYOR |
| Anim/determinizm | — | bu deltada ilgili dosya yok | Uygulanamaz (N/A) |

B) Bulgular

O-1 | ORTA | scripts/office_verifier_d139.ps1:76-79 (+70 kopya)
Senaryo: EAP='Continue' ile native stderr artik terminating error degil; cikti 2>&1 ile birlestirildigi
icin stlen>0 kosulu yalniz stderr'e yazan bir modulle de saglanir. `--self-test` girisi olmayan,
ama import/uyari satiri ile stderr'e tek satir yazip exit 0 veren bir modul, verifier'da "self-test
PASS" olarak olculur. Onceki davranista ayni modul scripti olduruyordu (CI kirmizi = fail-closed).
Yani bu delta, "bos cikti + exit 0 fail-open" korumasinin (ayni bloktaki yorum) etkisini stderr
uzerinden geri acıyor. Sinirlayici etken: exit 0 hala zorunlu ve ubuntu job'u self-test'leri ayrica
kosuyor; bu yuzden YUKSEK degil ORTA. (Davranis PS 5.1'de kosulmadi — UNVERIFIED (kosulmadi);
PowerShell semantigi okunarak cikarildi.)
Onerilen duzeltme: stlen'i yalniz stdout'tan hesapla (2>&1 yerine ayri yakalama) ya da self-test
ciktisinda zorunlu bir marker (or. "SELFTEST") ara; negatif test: yalniz stderr yazan sahte modul -> FAIL.

D-1 | DUSUK | scripts/ci_gate.py:522
Brief tablosu "ci_gate.py sablon sha256 pini" diyor; kod sha256 degil, D-NNN normalize edilmis bayt
karsilastirmasi yapiyor. Islevsel olarak esdeger gucte (sablon degisirse kopyalar korunan yol olur)
ama beyan ile kod uyusmuyor; ileride "pin" sanilarak sha256 kontrolunun var oldugu varsayilabilir.
Onerilen: ya gercek sha256 pini ekle ya da brief/AGENTS.md ifadesini "bayt-esitlik" olarak duzelt.

D-2 | DUSUK | scripts/office_verifier_d139.ps1:76-79
EAP geri yukleme try/finally icinde degil; python cagrisi terminating hata verirse scriptin kalani
'Continue' ile kosar ve sonraki hatalar sessizlesebilir. Onerilen: try/finally ile geri yukle.

D-3 | DUSUK | superagent/03_briefs/D-235_allowlist.json:15-88
PR kendi allowlist'ine 70 korunan scripts/office_verifier_*.ps1 dosyasini ekliyor (kapi girdisini PR
yaziyor). Telafi: gate:522 sablondan sapan kopyayi korunan yol sayiyor ve bu turda 70 kopya sablonla
bayt-esit olculdu. Kalan risk dusuk; sinif beyanli (ci_tanimi_pr_icinden).

Onceki tur bulgularinin durumu (drill13: yuksek 0, orta 0, dusuk 3 — onceki tur sayimlari:
yuksek=0 orta=0 dusuk=3):
- Onceki 3 DUSUK bulgu bu deltada degisen dosyalarda degil (delta yalniz verifier kopyalari +
  DECISION_LOG satiri + allowlist); KAPANIS durumlari bu turda yeniden olculmedi — ACIK/BILINMIYOR
  olarak isaretlenir, kod degismedigi icin yeni exposure yok.
- Onceki turlarin YUKSEK bulgu siniflari (G-1..G-9 mekanik kontrolleri) bu deltada ci_gate.py
  degismedigi icin ETKILENMEDI; negatif test listesi (G80-G91) yerinde duruyor (grep ile dogrulandi).

Kapsam-disi mimari gozlemler (D-24x adaylari, ORTA):
- review_provenance: tutarli sahte review kaydi mekanik engellenemez (AGENTS.md'de beyanli,
  D-220 operator capasi). Bu PR exposure'i artirmiyor; G-2/G-6 tutarsiz sahteciligi kapatiyor.
  -> D-241 adayi.
- ci_tanimi_pr_icinden: workflow/olcum betikleri PR'in surumudur; yalniz CODEOWNERS durdurur
  (branch protection yok). Pre-existing, beyanli. -> D-242 adayi.
- Squash-merge sonrasi reviewed_sha'nin master tarihinde bulunmamasi yapisal; bulgu degil.

C) Sonuc
YUKSEK: 0 ORTA: 1 DUSUK: 3
Incelenen tam SHA: 8166e45dcff1183a5475ba86cbda2844e7778d6b (base origin/master; delta tabani e44d78c)
Merge tavsiyesi: YUKSEK bulgu yok; O-1 (stderr'in self-test ciktisi sayilmasi) merge oncesi
kucuk bir sertlestirme ile kapatilabilir (stdout-only olcum veya marker). O-1 kapatilmadan merge
edilecekse operator bunu bilerek kabul etmeli; D-1/D-2/D-3 kapanis turunda duzeltilebilir.
Not: bu rapor zincirin yeni halkasidir; yuksek=0 verildigi icin kapanis kaydi bu raporla yazilabilir,
ancak O-1'in ORTA olarak acik kalmasi operator kararidir.

D) KANIT
komut: git --no-pager diff --numstat e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08 8166e45dcff1183a5475ba86cbda2844e7778d6b | exit: 0
komut: git --no-pager diff e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08 8166e45dcff1183a5475ba86cbda2844e7778d6b -- scripts/ci_gate.py | grep -c "^[+-]" | exit: 1
komut: python3 -c "import glob,re;t=open('scripts/office_verifier_d139.ps1').read();b=[f for f in glob.glob('scripts/office_verifier_d*.ps1') if f!='scripts/office_verifier_d139.ps1' and re.sub(r'D-\d+','D-NNN',open(f).read())!=re.sub(r'D-\d+','D-NNN',t)];print('farkli:',len(b),b[:5])" | exit: 0
komut: python3 -c "import json,hashlib;r=json.load(open('superagent/04_docs_memory_context/qa_reports/D-235-review.json'));print({k:r.get(k) for k in ('reviewer','builder','reviewed_sha','yuksek','orta','dusuk')});print('sha_ok',hashlib.sha256(open('superagent/03_briefs/D-235_INDEPENDENT_REVIEW.md','rb').read()).hexdigest()==r.get('report_sha256'))" | exit: 0
komut: grep -n "ErrorActionPreference" scripts/office_verifier_d139.ps1 | head | exit: 0
komut: grep -n "TEMPLATE\|tmpl" scripts/ci_gate.py | head -20 | exit: 0
komut: grep -n "G-[0-9]" scripts/ci_gate.py | exit: 0
komut: git --no-pager log --oneline -3 | exit: 0

## KANIT-ek (harness tamlik zorlayicisi — reviewer raporunda kisaltilmis/eksik komutlar)
komut: git diff e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08..8166e45dcff1183a5475ba86cbda2844e7778d6b -- scripts/ci_gate.py | exit: 0
komut: git diff e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08..8166e45dcff1183a5475ba86cbda2844e7778d6b -- scripts/ci_regression.txt tools/office_pilot.py | exit: 0
komut: git --no-pager diff e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08 8166e45dcff1183a5475ba86cbda2844e7778d6b -- scripts/ci_gate.py | head -160 | exit: 0
komut: git --no-pager diff e44d78ccd5cfe2ab00558d2eb35caa2fb1482b08 8166e45dcff1183a5475ba86cbda2844e7778d6b -- scripts/ci_regression.txt tools/office_pilot.py | head -160 | exit: 0
komut: grep -n "sablon\|sha256\|d139\|D-139" scripts/ci_gate.py | head -40 | exit: 0
komut: python3 -c "import glob,re;t=open('scripts/office_verifier_d139.ps1').read();b=[f for f in glob.glob('scripts/office_verifier_d*.ps1') if f!='scripts/office_verifier_d139.ps1' and open(f).read().replace(re.search(r'd\d+',f).group(),'D-139')!=t];print(len(b),b[:6])" | exit: 0
komut: grep -n "kapanis\|CLOSING\|reviewed_sha\|ancestor\|merge-base" scripts/ci_gate.py | head -30 | exit: 0

reviewer_model: deepseek-v4.1-flash (inference.freepi.ai, devin reviewbot cok-turlu)
builder_model: devin/swe-2.1
