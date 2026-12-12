# D-203 BRIEF — ofis_servis bayat-kayit kilitlenmesi (Office recovery P0)

## Problem (canli olculdu)
Bridge procesi oldu; Windows PID'i WUDFHost'a verdi. ofis_servis --baslat: pid sorgulanamiyor (erisim reddi) -> 'calisiyor OLABILIR' -> kayit KORUNUR + bridge HIC baslatilmaz. Port KAPALI olmasina ragmen. Kullanici terminal acmadan kurtulamaz — Office-first hedefini kiriyor.
## Kok neden
_baslat'ta ERISIM kontrolu port kanitini kullanmiyordu. Guncel yorum: ERISIM + port KAPALI yalniz portun o anda dinlenmedigini gosterir; mevcut surecin canli/olu durumu BELIRSIZ kalir. Kayit kesin bayat degil, "bayat sayilan" kayittir.
## Guncel davranis
ERISIM + port ACIK: eski temkin korunur; kayit korunur, servis yeniden baslatilmaz.
ERISIM + port KAPALI: kanit once `ofis_pids_stale.jsonl`'e dayanikli arsivlenir (arsiv-first), sonra servis baslatilir.
Arsiv yazimi basarisizsa FAIL-CLOSED: bayat kayit `ofis_pids.json`'da korunur ve servis BASLATILMAZ.
Baslatma sirasinda port ikinci kontrolden once dolarsa sahiplik belirsizdir: kayit korunur, kayitsiz sayilmaz, yeni servis baslatilmaz, kod 1.
Yeni surec bind hatasiyla/erken cikerse sahte basari bildirilmez: kod 1, olu cocuk PID'i kayda girmez, belirsiz bayat kayit geri yazilir.
KAPATMA mantigi (S24) DEGISMEZ — yabanci surece hic dokunulmaz.
## Test
S33 ERISIM+port ACIK temkinini, S34 ERISIM+port KAPALI arsiv+baslatma ana senaryosunu, S35/S36 arsiv-first FAIL-CLOSED ve iyilesmeyi, S38 Popen reddinde sahiplik korumasini dogrular.
S39 port yarisi + gercek bind erken-olumunu dogrular: yanlis basari yok, kod 1, bayat kayit geri yazilir.
S40 erken port yarisini dogrular: belirsiz kayit korunur, kayitsiz sayilmaz, servis baslatilmaz, kod 1.
Mevcut S17/S24 korunur; self-test tabani 40.
## Limit
ofis_servis.py 750 (delta supersessionlari rapor/DECISION_LOG'da beyanli).
## Risk / kalan gap
PID ve port olcumleri atomik degildir; TOCTOU tamamen yok edilemez. Arsiv-first + FAIL-CLOSED kanit/sahiplik kaybini engeller. Readiness dogrulamasi ve otomatik recovery tetikleyici ayri karar gap'leridir.
