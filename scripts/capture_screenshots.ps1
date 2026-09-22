# Arlington Live UI Screenshot Automation Script
# Uses Headless Google Chrome / Microsoft Edge with hardware WebGL swiftshader emulation

param(
    [string]$OutputDir = "docs/screenshots",
    [int]$Width = 1920,
    [int]$Height = 1080
)

$ErrorActionPreference = "Stop"

# Ensure output directory exists
if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
}

# Resolve browser executable
$BrowserPath = $null
$CandidatePaths = @(
    "C:\Program Files\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
)

foreach ($path in $CandidatePaths) {
    if (Test-Path $path) {
        $BrowserPath = $path
        break
    }
}

if (-not $BrowserPath) {
    Write-Error "No supported Chromium browser (Chrome or Edge) found on this machine."
    exit 1
}

Write-Host "Using browser engine: $BrowserPath" -ForegroundColor Cyan

$Targets = @(
    @{ Name = "map_overview.png"; Url = "http://localhost:3000/"; Wait = 9000; Desc = "Satellite Orthophoto Basemap" },
    @{ Name = "scenic_layout.png"; Url = "http://localhost:3000/?layout=scenic"; Wait = 9000; Desc = "Scenic Alpine Layout" },
    @{ Name = "3d_digital_twin.png"; Url = "http://localhost:3000/?lat=32.7473&lng=-97.0931&zoom=16.2&pitch=55&view=landmark"; Wait = 9000; Desc = "3D Digital Twin & AT&T Stadium" },
    @{ Name = "driver_cockpit.png"; Url = "http://localhost:3000/?view=nav"; Wait = 9000; Desc = "Driver Cockpit HUD" },
    @{ Name = "health_inspector.png"; Url = "http://localhost:3000/?view=health"; Wait = 9000; Desc = "Live Data Health Modal" }
)

foreach ($target in $Targets) {
    $outFile = Join-Path (Resolve-Path $OutputDir) $target.Name
    Write-Host "Capturing [$($target.Desc)] -> $($target.Name)..." -ForegroundColor Yellow

    $args = @(
        "--headless=new",
        "--hide-scrollbars",
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--virtual-time-budget=$($target.Wait)",
        "--window-size=$Width,$Height",
        "--screenshot=$outFile",
        $target.Url
    )

    Start-Process -FilePath $BrowserPath -ArgumentList $args -Wait
    
    if (Test-Path $outFile) {
        $fileSize = (Get-Item $outFile).Length
        Write-Host "  -> Successfully captured $($target.Name) ($([math]::Round($fileSize / 1024, 1)) KB)" -ForegroundColor Green
    } else {
        Write-Warning "  -> Failed to capture $($target.Name)"
    }
}

Write-Host "All UI screenshots captured successfully in $OutputDir!" -ForegroundColor Green
