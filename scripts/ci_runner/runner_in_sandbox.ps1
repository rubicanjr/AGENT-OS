# Sandbox ici: JIT yapilandirmali tek job'luk runner. Host dosyalarina erisim yok; io salt okunur ve host tarafindan 90 sn icinde silinir.
$ErrorActionPreference = 'Continue'
$env:PATH = 'C:\py;C:\py\Scripts;C:\git\cmd;C:\git\bin;C:\git\usr\bin;C:\node;C:\ghcli;' + $env:PATH
[Environment]::SetEnvironmentVariable('PATH', $env:PATH, 'Machine')
robocopy C:\runnerpkg C:\ar /E /NFL /NDL /NJH /NJS /NP | Out-Null
$jit = (Get-Content C:\io\jit.txt -Raw).Trim()
Set-Location C:\ar
Start-Process -FilePath C:\ar\run.cmd -ArgumentList '--jitconfig', $jit -NoNewWindow -Wait -RedirectStandardOutput C:\ar_run.txt
$jit = $null
Stop-Computer -Force
