# Host: sonsuz dongu; her turda yeni kayit anahtari, yeni sandbox, tek job. Durdurmak: C:\actions-sbx\DUR dosyasi olustur.
$D = 'C:\actions-sbx'
while (-not (Test-Path "$D\DUR")) {
  while (Get-Process vmmemWindowsSandbox, WindowsSandboxRemoteSession, WindowsSandboxServer -ErrorAction SilentlyContinue) { Start-Sleep 10 }
  $tok = & gh api -X POST repos/rubicanjr/AGENT-OS/actions/runners/registration-token --jq .token 2>$null
  if (-not $tok) { Start-Sleep 60; continue }
  [System.IO.File]::WriteAllText("$D\io\token.txt", $tok, [System.Text.UTF8Encoding]::new($false)); $tok = $null
  $p = Start-Process 'C:\Windows\System32\WindowsSandbox.exe' -ArgumentList "$D\runner.wsb" -PassThru
  Start-Sleep 30
  do { Start-Sleep 15 } while (Get-Process WindowsSandboxRemoteSession, WindowsSandboxServer -ErrorAction SilentlyContinue)
  $t = 0; while ((Get-Process vmmemWindowsSandbox, WindowsSandbox -ErrorAction SilentlyContinue) -and $t -lt 40) { Start-Sleep 5; $t++ }
  Remove-Item "$D\io\token.txt" -ErrorAction SilentlyContinue
  Start-Sleep 10
}
