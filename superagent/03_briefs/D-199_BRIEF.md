# D-199 BRIEF — Bridge tek-okuma snapshot

## Hedef
/events ve /board journal'i ayri ayri okuyor; istemci iki istegi birlestirdiginde yirtik anlik goruntu mumkun (kirmizi kanit: events=1 olay, board=2 satir). Dar cozum: yeni /snapshot endpoint'i events+board+waiting'i TEK okumadan uretir; mevcut endpoint'ler degismez (geriye uyum).

## Kirmizi kanit
Uretildi: payload(events) sonrasi journal'a yeni olay, payload(board) yeni olayi gorurken events gormez — torn=True.

## Kapsam
Tek urun yolu: tools/office_bridge.py (yeni endpoint + B13 testi). Limit 200 satir.

## Riskler
Journal okuma sonrasi degisirse snapshot yine eski kalir — bu dogal; garanti kapsam-ici tutarlilik, zamansizlik degil. Viewer'in /snapshot'a gecisi ayri karar.

## TRAP / gap
Bagimsiz review insan; builder yazamaz.
