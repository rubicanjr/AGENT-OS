# D-203 BRIEF — ofis_servis bayat-kayit kilitlenmesi (Office recovery P0)

## Problem (canli olculdu)
Bridge procesi oldu; Windows PID'i WUDFHost'a verdi. ofis_servis --baslat: pid sorgulanamiyor (erisim reddi) -> 'calisiyor OLABILIR' -> kayit KORUNUR + bridge HIC baslatilmaz. Port KAPALI olmasina ragmen. Kullanici terminal acmadan kurtulamaz — Office-first hedefini kiriyor.
## Kok neden
_baslat'ta ERISIM kontrolu port kontrolunden ONCE ve port kanitini hic kullanmiyor. Port KAPALI ise servis kesinlikle servis vermiyor demektir — kayit kesin bayattir.
## Fix
ERISIM + port ACIK: eski temkinli davranis korunur (bilinmeyen servis var). ERISIM + port KAPALI: kayit .stale olarak arsivlenir, servis baslatilir. Baslatma fail-closed degil cunku cakisma olsa bind hatasiyla zararsiz cikilir. KAPATMA mantigi (S24) DEGISMEZ — yabanci surece hic dokunulmaz.
## Test
S27: ERISIM+port kapali -> baslatir, kayit arsivlenir (RED-GREEN). S28: ERISIM+port acik -> korunur, baslatilmaz. Mevcut S17/S24 korunur.
## Limit
ofis_servis.py 603 -> 640 (supersession beyanli).
## Risk
Nadir yarış: gercek servis sorgulanamaz+henuz dinlemiyorsa cift baslatma — bind hatasi zararsiz, kayitli.
