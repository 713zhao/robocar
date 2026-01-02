# Preview what files would be synced (dry run mode)
# Usage: .\sync-to-pi-dry-run.ps1

# Configuration
$SOURCE_DIR = "C:\Projects\AI\makerobo_code\"
$PI_USER = "eric"
$PI_HOST = "192.168.18.69"
$PI_DEST = "/home/eric/makerobo_code"
$REMOTE = "${PI_USER}@${PI_HOST}:${PI_DEST}"

Write-Host "=== DRY RUN: Preview file changes ===" -ForegroundColor Cyan
Write-Host "Source: $SOURCE_DIR" -ForegroundColor Yellow
Write-Host "Destination: $REMOTE" -ForegroundColor Yellow
Write-Host ""
Write-Host "This will show what WOULD be transferred (no actual changes)" -ForegroundColor Magenta
Write-Host ""

# Check if rsync is available
$rsyncPath = $null

if (Get-Command rsync -ErrorAction SilentlyContinue) {
    $rsyncPath = "rsync"
} elseif (Get-Command wsl -ErrorAction SilentlyContinue) {
    $rsyncPath = "wsl"
    Write-Host "Using rsync via WSL" -ForegroundColor Green
} else {
    Write-Host "ERROR: rsync not found." -ForegroundColor Red
    exit 1
}

# Rsync options with --dry-run
$RSYNC_OPTIONS = @(
    "-avzh",
    "--dry-run",
    "--itemize-changes",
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
    $wslSource = $SOURCE_DIR -replace '\\', '/' -replace 'C:', '/mnt/c'
    & wsl rsync $RSYNC_OPTIONS $wslSource $REMOTE
} else {
    & rsync $RSYNC_OPTIONS $SOURCE_DIR $REMOTE
}

Write-Host "`n=== Dry run completed ===" -ForegroundColor Cyan
Write-Host "Legend:" -ForegroundColor Yellow
Write-Host "  >f = File would be copied (changed/new)" -ForegroundColor Green
Write-Host "  *deleting = File would be deleted on Pi" -ForegroundColor Red
Write-Host "  cd = Directory would be created" -ForegroundColor Green
