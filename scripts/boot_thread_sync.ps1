<#
.SYNOPSIS
    Integra O/S New-Thread Knowledge & Progress Boot Sync Wrapper (v8.2.2-PURPLE).

.DESCRIPTION
    Synchronizes a fresh Antigravity thread (new context window) with:
      1. Live Dragon/Genesis Kernel (127.0.0.1:8000), Flame Kernel, Cheshire Cat 30 Hz,
         Starfire Identity, Heimdall 3.1, Friday Fortress, and Dual-Clock Frame 2.
      2. True Geolocation & Sovereign Node Origin Lock (30.5888 N, -91.1673 W -> XPT_X02_Y06).
      3. Latest Sovereign Save State (The Hoard/CCID_<unix>.json + report + backend shard),
         CIT 12x10 Crosspoints, Lexicon Project, Seed Package & Quarterly MongoDB Save State.
      4. Canonical File-Point connectivity (53/53) & strict Rodin Memory Map verification.
      5. Master Backend Land Unification To-Do Queue (docs/BACKEND_LAND_UNIFICATION_TODO.md)
         and exact next-task briefing (e.g. Pass A-2).

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\Javon Jenkins\OneDrive\Desktop\Integra_Purple_SunBreathing\integra-homebase\scripts\boot_thread_sync.ps1"
    pwsh -NoProfile -File .\integra-homebase\scripts\boot_thread_sync.ps1 -AutoStartKernel
#>
param(
    [switch]$Json,
    [switch]$AutoStartKernel,
    [switch]$NoWriteSyncFile
)

$ErrorActionPreference = "Continue"

$HOMEBASE_DIR = Split-Path -Parent $PSScriptRoot
$VENV_PY      = Join-Path $HOMEBASE_DIR ".venv\Scripts\python.exe"
$SYNC_SCRIPT  = Join-Path $HOMEBASE_DIR "tools\boot_thread_sync.py"

if (-Not (Test-Path $VENV_PY)) {
    Write-Host "[INTEGRA BOOT SYNC] ERROR: Python venv not found at $VENV_PY"
    exit 1
}
if (-Not (Test-Path $SYNC_SCRIPT)) {
    Write-Host "[INTEGRA BOOT SYNC] ERROR: Sync script not found at $SYNC_SCRIPT"
    exit 1
}

$pyArgs = @("-X", "utf8", $SYNC_SCRIPT)
if ($Json)            { $pyArgs += "--json" }
if ($AutoStartKernel) { $pyArgs += "--auto-start-kernel" }
if ($NoWriteSyncFile) { $pyArgs += "--no-write-sync-file" }

& $VENV_PY @pyArgs
exit $LASTEXITCODE
