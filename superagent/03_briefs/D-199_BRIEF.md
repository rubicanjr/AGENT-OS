# D-199 BRIEF — Bridge tek-okuma snapshot

## Hedef
/events ve /board journal'i ayri ayri okuyor; istemci iki istegi birlestirdiginde yirtik anlik goruntu mumkun (kirmizi kanit: events=1 olay, board=2 satir). Dar cozum: yeni /snapshot endpoint'i events+board+waiting'i TEK okumadan uretir; mevcut endpoint'ler degismez (geriye uyum).

## Kirmizi kanit
Uretildi: payload(events) sonrasi journal'a yeni olay, payload(board) yeni olayi gorurken events gormez — torn=True.

## Kapsam
Tek urun yolu: tools/office_bridge.py (yeni endpoint + B13 testi). Limit 200 satir.

## delta-4 kapsam (journal ayrimi)
Eksik/okunamayan/ozel-dosya/bozuk-UTF8 ayrimi zorunlu. TOCTOU/ikinci-okuma yasak: gercek open/read sonucu tek binary okumada siniflanir. office_stream'a additive read_events_safe + parse tek-kaynak refactor (read_events davranisi degismez) — minimal unfreeze operatör yetkisi gerekir. office_bridge 269/270, office_stream 250/255, regression 23->27.

## delta-5 kapsam (windows remediation)
DSH gercek-windows FIX_REQUIRED: winerror-267 ayrimi (file-as-directory io: sinifi), O16c ACL temizligi, B25 windows NUL gercek olcumu. Test gevsetme/azaltma yok; limitler 270/255 korunur.

## Riskler
Journal okuma sonrasi degisirse snapshot yine eski kalir — bu dogal; garanti kapsam-ici tutarlilik, zamansizlik degil. Viewer'in /snapshot'a gecisi ayri karar.

## TRAP / gap
Bagimsiz review insan; builder yazamaz.
