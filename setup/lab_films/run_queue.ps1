# Overnight runner: renders the cleared jobs one after another on the graphics card, at ultra, with a rest of
# one ninth of every frame's time (90 % duty, see rest.py). Resumable: finished frames are never redone.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File run_queue.ps1
#
# It reads queue.txt next to this file before every job, so jobs can be added or reordered while it runs.
# One job per line:   film night desk  |  film night phone  |  finish night  |  lab lab1_neem
# A finished job is written to queue_done.txt. An empty queue is checked again every 20 s; the line "stop" ends it.
$ErrorActionPreference = 'Continue'
$here = $PSScriptRoot
$nc = Join-Path (Split-Path $here) 'nightcream_film'
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$q = Join-Path $here 'queue.txt'
$doneFile = Join-Path $here 'out\queue_done.txt'
$log = Join-Path $here 'out\queue_log.txt'
New-Item -ItemType Directory -Force (Join-Path $here 'out') | Out-Null
$own = New-Object System.Threading.Mutex($false, 'LumQueueRunner')
if (-not $own.WaitOne(0)) { Write-Output 'the runner is already running'; exit 0 }

function Write-Log($s) { ('{0:HH:mm:ss}  {1}' -f (Get-Date), $s) | Out-File $log -Append -Encoding ascii }

function Invoke-Blender([string[]]$a, [string]$name) {
    # quotes every path; both outputs go to a log per job
    $line = ($a | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }) -join ' '
    $o = Join-Path $here ("out\log_" + $name + ".txt")
    $p = Start-Process -FilePath $blender -ArgumentList $line -NoNewWindow -PassThru -Wait -RedirectStandardOutput $o -RedirectStandardError ($o -replace '\.txt$', '_err.txt')
    return $p.ExitCode
}

$fails = @{}
Write-Log "runner started, pid $PID"
while ($true) {
    $done = @(); if (Test-Path $doneFile) { $done = @(Get-Content $doneFile) }
    $jobs = @(); if (Test-Path $q) { $jobs = @(Get-Content $q | ForEach-Object { $_.Trim() } | Where-Object { $_ -and -not $_.StartsWith('#') }) }
    $job = $jobs | Where-Object { $done -notcontains $_ -and ($fails[$_] -as [int]) -lt 2 } | Select-Object -First 1
    if (-not $job) { Start-Sleep -Seconds 20; continue }
    if ($job -eq 'stop') { Write-Log 'stop'; break }
    $w = $job -split '\s+'
    $name = $job -replace '\s+', '_'
    Write-Log "START  $job"
    $ok = $false
    if ($w[0] -eq 'film') {
        $null = Invoke-Blender @('-b', '--factory-startup', '-P', (Join-Path $here 'rest.py'), '-P', (Join-Path $nc 'film.py'), '--', $nc, 'film', $w[1], $w[2], 'ultra') $name
        $n = @(Get-ChildItem (Join-Path $nc ("out\" + $w[1] + "\" + $w[2])) -Filter 'f_*.png' -ErrorAction SilentlyContinue).Count
        $ok = $n -ge 101
        Write-Log "frames $n"
    } elseif ($w[0] -eq 'finish') {
        $code = Invoke-Blender @('-b', '--factory-startup', '-P', (Join-Path $nc 'film.py'), '--', $nc, 'finish', $w[1], $(if ($w.Count -gt 2) { $w[2] } else { 'both' })) $name
        $ok = $code -eq 0
    } elseif ($w[0] -eq 'lab') {
        $to = Join-Path $here ("out\final\" + $w[1])
        $width = $(if ($w.Count -gt 2) { $w[2] } else { '1920' })
        $spp = $(if ($w.Count -gt 3) { $w[3] } else { '512' })
        $null = Invoke-Blender @('-b', '--factory-startup', '-P', (Join-Path $here 'rest.py'), '-P', (Join-Path $here 'lab_kit.py'), '--', $w[1], 'GPU', 'all', $width, $spp, $to) $name
        $n = @(Get-ChildItem $to -Filter 'f_*.png' -ErrorAction SilentlyContinue).Count
        $ok = $n -ge 78
        Write-Log "frames $n"
    } else { Write-Log "unknown job: $job"; $fails[$job] = 2; continue }
    if ($ok) { $job | Out-File $doneFile -Append -Encoding ascii; Write-Log "DONE   $job" }
    else { $fails[$job] = ($fails[$job] -as [int]) + 1; Write-Log "FAILED $job (try $($fails[$job]) of 2)" }
}
