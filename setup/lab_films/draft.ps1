# Draft frames of one leaf-to-lab pair on the PROCESSOR, and a contact sheet of them.
# At most two drafts run at once on the processor; one more may use the graphics card while no film is rendering.
#   powershell -NoProfile -ExecutionPolicy Bypass -File draft.ps1 -Pair lab1_neem -Frames 0,20,40,60,77 -Width 640 -Spp 32
param(
    [Parameter(Mandatory = $true)][string]$Pair,
    [string]$Frames = '0,20,40,60,77',
    [int]$Width = 640,
    [int]$Spp = 32
)
$Frames = ($Frames -split '[ ,]+' | Where-Object { $_ -ne '' }) -join ','
$Kit = Split-Path -Parent $MyInvocation.MyCommand.Path
$B = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$Out = Join-Path $Kit "out\draft\$Pair"
New-Item -ItemType Directory -Force $Out | Out-Null

# a film render is any Blender started with lab_films\rest.py: then the card is taken and drafts stay on the processor
$film = @(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -like '*lab_films*rest.py*' }).Count -gt 0
$names = if ($film) { 'LumLabDraftA', 'LumLabDraftB' } else { 'LumGpu', 'LumLabDraftA', 'LumLabDraftB' }
$slots = @($names | ForEach-Object { New-Object System.Threading.Mutex($false, $_) })
try { $got = [System.Threading.WaitHandle]::WaitAny($slots) }
catch [System.Threading.AbandonedMutexException] { $got = $_.Exception.MutexIndex }
try {
    $dev = if ($names[$got] -eq 'LumGpu') { 'GPU' } else { 'CPU' }
    $log = Join-Path $Out 'log.txt'
    $al = @('-b', '--factory-startup', '-t', '6', '-P', "`"$Kit\lab_kit.py`"", '--', $Pair, $dev, $Frames, $Width, $Spp, "`"$Out`"")
    $p = Start-Process $B -ArgumentList $al -NoNewWindow -PassThru -RedirectStandardOutput $log -RedirectStandardError "$log.err"
    $null = $p.Handle
    try { $p.PriorityClass = 'BelowNormal' } catch { }
    $p.WaitForExit()
    Get-Content $log, "$log.err" | Select-String -Pattern 'LABFRAME|LAB_DONE|Error|Traceback|File "|line \d+' | ForEach-Object { $_.Line }
}
finally { $slots[$got].ReleaseMutex() }

$fs = @($Frames -split ',' | ForEach-Object { Join-Path $Out ('f_{0:D4}.png' -f [int]$_) } | Where-Object { Test-Path $_ })
if ($fs.Count) {
    $list = Join-Path $Out 'list.txt'
    [IO.File]::WriteAllLines($list, @($fs | ForEach-Object { "file '" + $_.Replace('\', '/') + "'" }))
    $cols = [Math]::Min(2, $fs.Count); $rows = [Math]::Ceiling($fs.Count / $cols)
    & ffmpeg -v error -y -f concat -safe 0 -i $list -vf "scale=960:-2,tile=${cols}x${rows}:padding=6" -frames:v 1 -q:v 2 (Join-Path $Out 'sheet.jpg')
    Write-Host "SHEET $Out\sheet.jpg"
}
