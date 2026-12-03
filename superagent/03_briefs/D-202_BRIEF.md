# D-202 BRIEF — office_control POSIX/Linux adaptasyonu (Oracle ARM64 hazirligi)

## Hedef
Oracle Linux ARM64 deployment icin tek bloke edici modulun (office_control) platform bagimliliklarini minimum diff ile gidermek. Windows destegi BOZULMAYACAK.
## Kapsam (unfreeze_scope)
- tools/office_control.py: icacls cagrisi os.name=='nt' guard'i; verifier powershell/pwsh secimi.
## Bulgular (olculdu)
- clip.exe zaten graceful (except->False). token_dir LOCALAPPDATA yoksa ~/agent_os'a dusuyor (tasinabilir).
- icacls Linux'ta FileNotFoundError -> OSError yakalaniyor ama anlamsiz cagri+WARN gurultusu; chmod 600 POSIX'te zaten dogru ACL.
- verifier powershell hardcode; Linux'ta pwsh varsa kullanilabilmeli (PS cross-platform).
## Test
mevcut 22/22 korunur + C22 posix-simulasyon (icacls hic cagrilmaz) + C23 _ps() her zaman string.
## Limit
office_control.py 310 -> 340 (supersession, DECISION_LOG'da beyanli).
## Risk
os.name monkeypatch test izolasyonu; pwsh yoksa davranis degismez (graceful).
## Durma
Windows self-test'te 22 mevcut kontrol kirilirsa DUR.
