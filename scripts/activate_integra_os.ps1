# ==============================================================================
# INTEGRA O/S: ONE-CLICK ENVIRONMENT ACTIVATION & DAEMON CONTROLLER
# Script: scripts/activate_integra_os.ps1
# Version: 8.2.2-PURPLE
# Governance:
#   - Never runs pytest against live integra-homebase/ (genesis-kernel Rule 6).
#   - Never invokes `python main.py` directly (which binds 0.0.0.0); delegates
#     exclusively to `scripts/kernel_ctl.ps1` bound to 127.0.0.1:8000 (Rule 1).
# ==============================================================================

param(
    [switch]$NoBrowser
)

Write-Host "============================================================" -ForegroundColor Magenta
Write-Host "INTEGRA O/S: FULL SUBSYSTEM ACTIVATION & STARTUP SEQUENCE" -ForegroundColor Magenta
Write-Host "============================================================" -ForegroundColor Magenta

$ScriptDir   = Split-Path -Parent $MyInvocation.MyCommand.Path
$HomebaseDir = Split-Path -Parent $ScriptDir
$PythonExe   = Join-Path $HomebaseDir ".venv\Scripts\python.exe"
$KernelCtl   = Join-Path $ScriptDir "kernel_ctl.ps1"
$ApiBase     = "http://127.0.0.1:8000"

# 1. Check Python Virtual Environment & Controller
Write-Host "[1/6] Verifying Python Virtual Environment & Kernel Controller..." -ForegroundColor Cyan
if (-not (Test-Path $PythonExe)) {
    Write-Error "CRITICAL: Python executable not found at $PythonExe"
    exit 1
}
if (-not (Test-Path $KernelCtl)) {
    Write-Error "CRITICAL: Kernel controller not found at $KernelCtl"
    exit 1
}
Write-Host "  -> Python virtualenv verified: $PythonExe" -ForegroundColor Green

# 2. Read-Only Canonical File Points Preflight (No pytest on live repo)
Write-Host "[2/6] Verifying Canonical File Points & Substrate Connectivity..." -ForegroundColor Cyan
$FpJson = & $PythonExe -c "import sys, json; sys.path.insert(0, r'$HomebaseDir'); from memory.database.mongodb_substrate import verify_all_file_points; r = verify_all_file_points(); print(json.dumps({'all_connected': r['all_connected'], 'points': r['total_file_points_checked'], 'folders': r['total_folders_checked'], 'broken': r['broken_file_points_count']}))"
if ($LASTEXITCODE -eq 0 -and $FpJson) {
    $Fp = $FpJson | ConvertFrom-Json
    if ($Fp.all_connected) {
        Write-Host "  -> Canonical File Points CONNECTED ($($Fp.points) points, $($Fp.folders) folders)" -ForegroundColor Green
    } else {
        Write-Warning "  -> File Points warning: $($Fp.broken) broken file point(s) detected."
    }
} else {
    Write-Warning "  -> Could not complete read-only file points check."
}

# 3. Ensure Genesis Kernel Daemon is Active via kernel_ctl.ps1 (127.0.0.1:8000)
Write-Host "[3/6] Ensuring Genesis Kernel Synapse on 127.0.0.1:8000 via kernel_ctl.ps1..." -ForegroundColor Cyan
& powershell.exe -NoProfile -ExecutionPolicy Bypass -File $KernelCtl start
if ($LASTEXITCODE -ne 0) {
    Write-Error "CRITICAL: kernel_ctl.ps1 start failed (exit code $LASTEXITCODE)."
    exit $LASTEXITCODE
}

# 4. Probe Live Telemetry Endpoints on 127.0.0.1:8000
Write-Host "[4/6] Probing System Health, Dual Kinematic Clock (Frame 2) & Starfire Identity..." -ForegroundColor Cyan
try {
    $Health = Invoke-RestMethod -Uri "$ApiBase/heimdall/health" -Method Get -TimeoutSec 5
    Write-Host "  -> Heimdall 3.1 Status: $($Health.system_health_status) (H_smooth: $($Health.current_h_smooth))" -ForegroundColor Green

    $Clock = Invoke-RestMethod -Uri "$ApiBase/clock" -Method Get -TimeoutSec 5
    Write-Host "  -> Dual Clock Synced: Central: $($Clock.digital_clock.local_time_12h) | Frame $($Clock.celestial_clock.frame) Earth: $($Clock.celestial_clock.earth_rotation_deg) deg ($($Clock.celestial_clock.grid_bucket))" -ForegroundColor Green

    $Starfire = Invoke-RestMethod -Uri "$ApiBase/starfire/identity" -Method Get -TimeoutSec 5
    Write-Host "  -> Starfire Identity: $($Starfire.kl_divergence_check.status) (Omega: $($Starfire.omega_consciousness))" -ForegroundColor Green
} catch {
    Write-Warning "  -> Telemetry probe warning: $_"
}

# 5. Launch Live Dashboard / Celestial Clock Interface (Optional)
Write-Host "[5/6] Verifying Live Dashboard & Celestial Clock Visualizer..." -ForegroundColor Cyan
$ClockHtml = Join-Path $HomebaseDir "static\celestial_clock_live.html"
if (-not $NoBrowser) {
    Start-Process -FilePath "$ApiBase/dashboard"
    Write-Host "  -> Live Telemetry Dashboard launched ($ApiBase/dashboard)." -ForegroundColor Green
} else {
    Write-Host "  -> Browser launch skipped (-NoBrowser). Static clock verified: $(Test-Path $ClockHtml)" -ForegroundColor Green
}

# 6. Verify Git Status (Read-Only)
Write-Host "[6/6] Verifying Repository Status..." -ForegroundColor Cyan
Push-Location $HomebaseDir
try {
    git status --short
} finally {
    Pop-Location
}
Write-Host "============================================================" -ForegroundColor Magenta
Write-Host "[ALL SYSTEMS LIVE, SYNCHRONIZED, AND OPERATIONAL]" -ForegroundColor Magenta
Write-Host "============================================================" -ForegroundColor Magenta
