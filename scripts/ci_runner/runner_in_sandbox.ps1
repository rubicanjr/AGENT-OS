# Sandbox ici: tek job'luk (ephemeral) GitHub runner. Host dosyalarina erisim yok; yalniz salt okunur araclar ve io klasoru.
$ErrorActionPreference = 'Continue'
$env:PATH = 'C:\py;C:\py\Scripts;C:\git\cmd;C:\git\bin;C:\git\usr\bin;C:\node;C:\ghcli;' + $env:PATH
[Environment]::SetEnvironmentVariable('PATH', $env:PATH, 'Machine')
$log = 'C:\io\sbx.log'
robocopy C:\runnerpkg C:\ar /E /NFL /NDL /NJH /NJS /NP | Out-Null
$tok = (Get-Content C:\io\token.txt -Raw).Trim(); Remove-Item C:\io\token.txt -Force
$name = 'agentos-sbx-' + (Get-Date -Format 'MMddHHmmss')
Set-Location C:\ar
& .\config.cmd --unattended --ephemeral --url https://github.com/rubicanjr/AGENT-OS --token $tok --name $name --labels agentos --work C:\w --replace *> $null
Add-Content $log "$(Get-Date -Format o) config=$LASTEXITCODE name=$name"
& .\run.cmd *> C:\io\run_last.log
Add-Content $log "$(Get-Date -Format o) run_exit=$LASTEXITCODE"
Stop-Computer -Force
