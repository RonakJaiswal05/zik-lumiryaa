# LUMIRYAA product films on a Windows PC with an NVIDIA card (built for an RTX 3060 Ti):
# render the four packs, lay them on the approved backgrounds, encode the site videos.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File run_on_pc.ps1 test [quality]
#       16 check frames (4 products x desktop/phone x 2 angles) at full size, each already laid on
#       its background (out\check\<product>\<desk|phone>\comp_0000.png and comp_0050.png), plus the
#       time per frame and the estimated time and finish clock for the films.
#
#   powershell -NoProfile -ExecutionPolicy Bypass -File run_on_pc.ps1 film [quality] [products...]
#       the films, product by product (night, cleanser, serum, spf unless named). After each product:
#       out\site\lumiryaa_<product>_desk.mp4 and _phone.mp4 (+ their frames). Resumable: run the
#       same command again after any stop and it carries on where it stopped.
#
#   quality: ultra (default: the best, 4K supersampled) | high (about half the time) | final | fast
#
# The PC is kept awake while this runs. Nothing is uploaded anywhere.

param(
    [string]$Mode = 'test',
    [string]$Quality = 'ultra',
    [Parameter(ValueFromRemainingArguments = $true)][string[]]$Products
)
$ErrorActionPreference = 'Continue'
$Kit = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Kit
$Out = Join-Path $Kit 'out'
New-Item -ItemType Directory -Force $Out | Out-Null

if (@('ultra', 'high', 'final', 'fast', 'draft') -notcontains $Quality) {
    $Products = @($Quality) + @($Products)
    $Quality = 'ultra'
}
$Products = @($Products | Where-Object { $_ })
if ($Products.Count -eq 0) { $Products = @('night', 'cleanser', 'serum', 'spf') }

# keep the PC awake (not the screen) while this window is open
try {
    Add-Type -Namespace LumW -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);'
    [LumW.Power]::SetThreadExecutionState([uint32]2147483649) | Out-Null
} catch { }

# Blender 5.x
$B = $env:BLENDER
if (-not $B) {
    $cands = @()
    foreach ($root in @("$env:ProgramFiles\Blender Foundation", "${env:ProgramFiles(x86)}\Steam\steamapps\common")) {
        if (Test-Path $root) { $cands += Get-ChildItem -Path $root -Recurse -Depth 2 -Filter blender.exe -ErrorAction SilentlyContinue }
    }
    $B = ($cands | Sort-Object { $_.Directory.Name } -Descending | Select-Object -First 1).FullName
}
if (-not $B -or -not (Test-Path $B)) {
    Write-Host 'Blender is not installed. Install Blender 5.3 for Windows from https://www.blender.org/download/ and run this again.'
    exit 1
}
$ver = (& $B --version 2>$null | Select-Object -First 1)
Write-Host "Using $ver  ($B)"
if ("$ver" -notmatch 'Blender 5\.') { Write-Host 'This kit needs Blender 5.x (5.3 tested).'; exit 1 }

$Show = 'FRAME|FRAMING|CYCLES_DEVICE|FINISH|ALL_DONE|BLENDER|Error|Traceback|line \d+'

function Invoke-Blender([string]$Log, [string[]]$A) {
    $sw = New-Object System.IO.StreamWriter($Log, $true)
    try {
        & $B -b --factory-startup -P (Join-Path $Kit 'film.py') -- $Kit @A 2>&1 | ForEach-Object {
            $l = "$_"
            $sw.WriteLine($l)
            if ($l -match $Show) { Write-Host $l; $sw.Flush() }
        }
    } finally { $sw.Close() }
}

if ($Mode -eq 'test') {
    $log = Join-Path $Out 'test_log.txt'
    Remove-Item $log -ErrorAction SilentlyContinue
    Write-Host "Test, quality $Quality : 16 frames at full size. The first frame is slower (one-time GPU set-up)."
    Invoke-Blender $log @('test', 'all', 'both', $Quality)
    $lines = Get-Content $log
    $dev = $lines | Where-Object { $_ -match '^CYCLES_DEVICE' } | ForEach-Object { ($_ -split ' ')[1] } | Sort-Object -Unique
    Write-Host ''
    Write-Host "GPU back-end used: $($dev -join ', ')   (must be OPTIX or CUDA; CPU means the graphics card was not used)"
    $t = @{}
    foreach ($l in $lines) {
        if ($l -match '^FRAME (\w+) (desk|phone) 0050\s+([\d.]+)s') { $t["$($Matches[1])_$($Matches[2])"] = [double]$Matches[3] }
    }
    $total = 0
    foreach ($p in @('night', 'cleanser', 'serum', 'spf')) {
        if ($t.ContainsKey("${p}_desk") -and $t.ContainsKey("${p}_phone")) {
            $s = 101 * ($t["${p}_desk"] + $t["${p}_phone"]) + 240
            $total += $s
            Write-Host ('{0,-9} desk {1,5:N0}s  phone {2,5:N0}s per frame  ->  about {3:N0} h {4:N0} min' -f $p, $t["${p}_desk"], $t["${p}_phone"], [math]::Floor($s / 3600), (($s % 3600) / 60))
        }
    }
    if ($total -gt 0) {
        $end = (Get-Date).AddSeconds($total)
        Write-Host ('All four at {0}: about {1:N0} h {2:N0} min, finishing around {3} if started now.' -f $Quality, [math]::Floor($total / 3600), (($total % 3600) / 60), $end.ToString('ddd HH:mm'))
        Write-Host "(quality 'high' takes roughly half of 'ultra')"
    }
    Write-Host ''
    Write-Host 'Look at the frames laid on the backgrounds: out\check\<product>\desk\comp_0000.png, comp_0050.png (and phone).'
    $zip = Join-Path ([Environment]::GetFolderPath('Desktop')) 'lumiryaa_test_out.zip'
    Remove-Item $zip -ErrorAction SilentlyContinue
    $send = Join-Path $Out 'test_send'
    Remove-Item $send -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $send | Out-Null
    foreach ($f in Get-ChildItem -Path (Join-Path $Out 'check') -Recurse -Filter 'comp_*.png') {
        Copy-Item $f.FullName (Join-Path $send ('{0}_{1}_{2}' -f $f.Directory.Parent.Name, $f.Directory.Name, $f.Name))
    }
    Copy-Item $log $send
    Compress-Archive -Path (Join-Path $send '*') -DestinationPath $zip
    Write-Host "Done $(Get-Date -Format 'HH:mm'). The check pictures are also in $zip"
}
elseif ($Mode -eq 'film') {
    $log = Join-Path $Out 'film_log.txt'
    Write-Host "Films, quality $Quality, in this order: $($Products -join ' '). Leave the PC on; the screen may turn off."
    foreach ($p in $Products) {
        "=== $p  $(Get-Date)" | Tee-Object -FilePath $log -Append
        Invoke-Blender $log @('film', $p, 'both', $Quality)
        Invoke-Blender $log @('finish', $p, 'both')
        "=== $p finished $(Get-Date)" | Tee-Object -FilePath $log -Append
    }
    $site = Join-Path $Out 'site'
    Write-Host ''
    Write-Host "Done $(Get-Date -Format 'ddd HH:mm'). The videos:"
    Get-ChildItem -Path $site -Filter '*.mp4' -ErrorAction SilentlyContinue | ForEach-Object { Write-Host ('  {0}  {1:N1} MB' -f $_.FullName, ($_.Length / 1MB)) }
    $zip = Join-Path ([Environment]::GetFolderPath('Desktop')) 'lumiryaa_films.zip'
    Remove-Item $zip -ErrorAction SilentlyContinue
    $mp4 = @(Get-ChildItem -Path $site -Filter '*.mp4' -ErrorAction SilentlyContinue)
    if ($mp4.Count -gt 0) { Compress-Archive -Path $mp4.FullName -DestinationPath $zip; Write-Host "All videos zipped: $zip" }
}
else {
    Write-Host 'Use: run_on_pc.ps1 test [ultra|high|final|fast]   or   run_on_pc.ps1 film [ultra|high|final|fast] [night cleanser serum spf]'
}
