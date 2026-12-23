# Restarts the overnight runner right after a finished frame (used when rest.py, a label or a look changes).
$here = $PSScriptRoot
$run = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -like '*-File*run_queue.ps1*' }
$job = Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $run.ProcessId -contains $_.ParentProcessId }
if ($job) {
    $log = Get-ChildItem (Join-Path $here 'out\log_*.txt') | Where-Object { $_.Name -notlike '*_err.txt' } | Sort-Object LastWriteTime | Select-Object -Last 1
    $n = @(Select-String -Path $log.FullName -Pattern '^(FRAME|LABFRAME) ').Count
    $end = (Get-Date).AddMinutes(6)
    while ((Get-Date) -lt $end -and -not (Get-Process -Id $job.ProcessId -ErrorAction SilentlyContinue).HasExited -and @(Select-String -Path $log.FullName -Pattern '^(FRAME|LABFRAME) ').Count -le $n) { Start-Sleep -Milliseconds 300 }
}
$run | ForEach-Object { Stop-Process -Id $_.ProcessId -Confirm:$false }
$job | ForEach-Object { Stop-Process -Id $_.ProcessId -Confirm:$false -ErrorAction SilentlyContinue }
$p = Start-Process powershell -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', (Join-Path $here 'run_queue.ps1') -WindowStyle Hidden -PassThru
Write-Output ("stopped {0} / {1}, runner restarted as {2}" -f ($run.ProcessId -join ','), ($job.ProcessId -join ','), $p.Id)
