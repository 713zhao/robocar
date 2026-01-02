# Sync only changed, new, or deleted files to Raspberry Pi
# Usage: .\sync-to-pi.ps1

# Configuration
$SOURCE_DIR = "C:\Projects\AI\makerobo_code\"
$PI_USER = "eric"
$PI_HOST = "192.168.18.69"
$PI_DEST = "/home/eric/makerobo_code"
$REMOTE = "${PI_USER}@${PI_HOST}:${PI_DEST}"

Write-Host "=== Syncing files to Raspberry Pi ===" -ForegroundColor Cyan
Write-Host "Source: $SOURCE_DIR" -ForegroundColor Yellow
Write-Host "Destination: $REMOTE" -ForegroundColor Yellow
Write-Host ""

# Check if rsync is available (via WSL, Cygwin, or native Windows rsync)
$rsyncPath = $null

# Try to find rsync
if (Get-Command rsync -ErrorAction SilentlyContinue) {
    $rsyncPath = "rsync"
} elseif (Get-Command wsl -ErrorAction SilentlyContinue) {
    # Use WSL's rsync
    $rsyncPath = "wsl"
    Write-Host "Using rsync via WSL" -ForegroundColor Green
} else {
    Write-Host "ERROR: rsync not found. Please install either:" -ForegroundColor Red
    Write-Host "  1. WSL (Windows Subsystem for Linux)" -ForegroundColor Red
    Write-Host "  2. Git for Windows (includes rsync)" -ForegroundColor Red
    Write-Host "  3. Cygwin with rsync package" -ForegroundColor Red
    exit 1
}

# Rsync options:
# -a : archive mode (recursive, preserves permissions, timestamps, etc.)
# -v : verbose
# -z : compress during transfer
# -h : human-readable numbers
# --progress : show progress
# --delete : delete files on destination that don't exist in source
# --exclude : exclude patterns (e.g., .git, build folders)

$RSYNC_OPTIONS = @(
    "-avzh",
    "--progress",
    "--delete",
    "--exclude=.git/",
    "--exclude=.vscode/",
    "--exclude=node_modules/",
    "--exclude=build/",
    "--exclude=*.o",
    "--exclude=*.exe",
    "--exclude=__pycache__/",
    "--exclude=*.pyc",
    "--exclude=.DS_Store"
)

if ($rsyncPath -eq "wsl") {
    # Convert Windows path to WSL path
    $wslSource = $SOURCE_DIR -replace '\\', '/' -replace 'C:', '/mnt/c'
    
    Write-Host "Syncing files..." -ForegroundColor Green
    & wsl rsync $RSYNC_OPTIONS $wslSource $REMOTE
} else {
    Write-Host "Syncing files..." -ForegroundColor Green
    & rsync $RSYNC_OPTIONS $SOURCE_DIR $REMOTE
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n=== Sync completed successfully ===" -ForegroundColor Green
} else {
    Write-Host "`n=== Sync failed with error code: $LASTEXITCODE ===" -ForegroundColor Red
    exit $LASTEXITCODE
}
