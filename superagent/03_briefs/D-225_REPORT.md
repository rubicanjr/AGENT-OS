# D-225 RAPOR · pilot harness v3 oturum kimliği biçimi

## Gercek Durum (kanita bagli)

Degisen dosyalar (yol, +/- satir):
- tools/office_pilot.py (+1/-1): SESSION regex `devin-[a-f0-9]{32}` -> `(?:devin-)?[a-f0-9]{32}` (satir 18)
- tools/test_office_pilot.py (+6/-0): test_bare_session_id — ciplak hex saglayici kimligiyle verified
- superagent/03_briefs/D-225_BRIEF.md (yeni), D-225_allowlist.json (yeni), scripts/office_verifier_d225.ps1 (yeni, D-139 bayt-esit kopya)

Self-test sayimlari (VM, python3):
- python3 tools/test_office_pilot.py --self-test: exit=0, CONTRACT satirlari D205-OK/BARE/BLOB/SESSION dahil verified/ON_HOLD beklentileri birebir
- yeni test ciktisi: `CONTRACT D205-BARE <sha> WAITING_DECISION verified 14`
- bash scripts/ci_verify.sh: tek FAIL = "head DECISION_LOG'da D-225 satiri var" (kapanis kaydi henuz yok — beklenen asama); diger tum adimlar OK, gate'in kendisi "korunan yola dokunulmadi" olctu

Olcum kanitlari (21 Aralik, api.devin.ai probe):
- create 200: session_id len=32, devin- oneki YOK
- GET bare -> 200, GET devin-prefixed -> 200 (iki bicim de kabul)
- canli pilot builder 202284242d2840dd8c2faee718f46be6: evidence.verify verified, 14/14 dosya, blobs_match True

TRAP raporu: T1-T16 gozden gecti — yeni varlik/paket/CDN yok, test gevsetilmedi (yalniz ekleme),
limitler: office_pilot.py 409/420, test 551/570, brief 42/100.

Gaps: v3 LIST endpoint'i PAT ile 0 oturum donduruyor (sebebi olculmedi, pilot akisi liste kullanmiyor);
suspended/inactivity durumunda collect() builder_stopped yazar — 5 sn'lik poll ile finished penceresi
yakalanir, ilk pilotta sorun olmadi; iyilestirme ayri karar.

commit/verify/denetim yapilmadi beyani: bu commit yalniz kendi dalimda; verify CI'da kosacak,
bagimsiz review ve DECISION_LOG kapanisi operator yetkisiyle ayri commit.
