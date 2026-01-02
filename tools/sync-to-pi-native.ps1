# Native PowerShell sync to Raspberry Pi using SSH/SCP with tar
# No WSL or rsync required - uses Windows built-in SSH client
# Uses tar to reduce password prompts
# Usage: .\sync-to-pi-native.ps1

# Configuration
$SOURCE_DIR = "C:\Projects\AI\makerobo_code\"
$PI_USER = "eric"
$PI_HOST = "192.168.18.69"
$PI_DEST = "/home/eric/makerobo_code"
$REMOTE = "${PI_USER}@${PI_HOST}"

# Files and folders to exclude
$EXCLUDE_PATTERNS = @(
    ".git",
    ".vscode",
    "node_modules",
    "build",
    "*.o",
    "*.exe",
    "__pycache__",
    "*.pyc",
    ".DS_Store"
)

Write-Host "=== Syncing files to Raspberry Pi ===" -ForegroundColor Cyan
Write-Host "Source: $SOURCE_DIR" -ForegroundColor Yellow
Write-Host "Destination: $REMOTE`:$PI_DEST" -ForegroundColor Yellow
Write-Host ""

# Check if SSH is available
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: SSH not found. Please install OpenSSH Client:" -ForegroundColor Red
    Write-Host "  Settings > Apps > Optional Features > Add a feature > OpenSSH Client" -ForegroundColor Red
    exit 1
}

# Test SSH connection
Write-Host "Testing connection to Raspberry Pi..." -ForegroundColor Green
Write-Host "You may be prompted for a password..." -ForegroundColor Yellow
Write-Host ""
ssh -o ConnectTimeout=10 $REMOTE "echo OK"
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Cannot connect to $REMOTE" -ForegroundColor Red
    Write-Host "Please ensure:" -ForegroundColor Yellow
    Write-Host "  1. Raspberry Pi is powered on and accessible at $PI_HOST" -ForegroundColor Yellow
    Write-Host "  2. SSH is enabled on the Pi" -ForegroundColor Yellow
    Write-Host "  3. You entered the correct password" -ForegroundColor Yellow
    exit 1
}
Write-Host "Connection successful!" -ForegroundColor Green
Write-Host ""

# Create a temporary archive of files to sync
Write-Host "Preparing files for sync..." -ForegroundColor Green
$tempArchive = [System.IO.Path]::GetTempFileName() + ".tar.gz"

# Build exclude parameters for tar
$excludeArgs = @()
foreach ($pattern in $EXCLUDE_PATTERNS) {
    $excludeArgs += "--exclude=$pattern"
}

# Create tar archive (using tar.exe which comes with Windows 10+)
Push-Location $SOURCE_DIR
Write-Host "Creating archive..." -ForegroundColor Green
& tar.exe -czf $tempArchive $excludeArgs * 2>$null
$tarExitCode = $LASTEXITCODE
Pop-Location

if ($tarExitCode -ne 0) {
    Write-Host "ERROR: Failed to create archive" -ForegroundColor Red
    Remove-Item $tempArchive -ErrorAction SilentlyContinue
    exit 1
}

$archiveSize = (Get-Item $tempArchive).Length / 1MB
Write-Host "Archive created: $([math]::Round($archiveSize, 2)) MB" -ForegroundColor Cyan
Write-Host ""

# Prepare destination directory
Write-Host "Preparing destination on Raspberry Pi..." -ForegroundColor Green
ssh $REMOTE "mkdir -p $PI_DEST"
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to create destination directory" -ForegroundColor Red
    Remove-Item $tempArchive
    exit 1
}

# Copy archive to Pi
Write-Host "Transferring archive to Raspberry Pi..." -ForegroundColor Green
Write-Host "(This may take a moment...)" -ForegroundColor Yellow
scp $tempArchive "${REMOTE}:/tmp/sync.tar.gz"
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to transfer archive" -ForegroundColor Red
    Remove-Item $tempArchive
    exit 1
}

# Extract on Pi
Write-Host "Extracting files on Raspberry Pi..." -ForegroundColor Green
ssh $REMOTE "cd $PI_DEST && tar -xzf /tmp/sync.tar.gz && rm /tmp/sync.tar.gz"
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to extract archive on Pi" -ForegroundColor Red
    Remove-Item $tempArchive
    exit 1
}

# Clean up local archive
Remove-Item $tempArchive

Write-Host ""
Write-Host "=== Sync completed successfully ===" -ForegroundColor Green
exit 0
