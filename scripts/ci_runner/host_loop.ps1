# Host: sonsuz dongu; her turda JIT (tek runner'a ozel, ephemeral) yapilandirma, yeni sandbox, tek job. Durdurmak: C:\actions-sbx\DUR dosyasi.
$D = 'C:\actions-sbx'
while (-not (Test-Path "$D\DUR")) {
  while (Get-Process vmmemWindowsSandbox, WindowsSandboxRemoteSession, WindowsSandboxServer -ErrorAction SilentlyContinue) { Start-Sleep 10 }
  $name = 'agentos-sbx-' + (Get-Date -Format 'MMddHHmmss')
  $jit = & gh api -X POST repos/rubicanjr/AGENT-OS/actions/runners/generate-jitconfig -f name=$name -F runner_group_id=1 -f 'labels[]=self-hosted' -f 'labels[]=agentos' -f work_folder=C:\w --jq .encoded_jit_config 2>$null
  if (-not $jit) { Start-Sleep 60; continue }
  [System.IO.File]::WriteAllText("$D\io\jit.txt", $jit, [System.Text.UTF8Encoding]::new($false)); $jit = $null
  Start-Process 'C:\Windows\System32\WindowsSandbox.exe' -ArgumentList "$D\runner.wsb" | Out-Null
  Start-Sleep 90
  Remove-Item "$D\io\jit.txt" -ErrorAction SilentlyContinue
  do { Start-Sleep 15 } while (Get-Process WindowsSandboxRemoteSession, WindowsSandboxServer -ErrorAction SilentlyContinue)
  $t = 0; while ((Get-Process vmmemWindowsSandbox, WindowsSandbox -ErrorAction SilentlyContinue) -and $t -lt 40) { Start-Sleep 5; $t++ }
  Start-Sleep 10
}
