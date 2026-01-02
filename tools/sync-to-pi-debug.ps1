# Enhanced sync script with detailed error checking and diagnostics
# Usage: .\sync-to-pi-debug.ps1

# Configuration
$SOURCE_DIR = "C:\Projects\AI\makerobo_code\"
$PI_USER = "eric"
$PI_HOST = "192.168.18.69"
$PI_DEST = "/home/eric/makerobo_code"
$REMOTE = "${PI_USER}@${PI_HOST}:${PI_DEST}"

Write-Host "=== Sync Diagnostics and File Transfer ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check source directory
Write-Host "[1/5] Checking source directory..." -ForegroundColor Yellow
if (Test-Path $SOURCE_DIR) {
    Write-Host "  ✓ Source directory exists: $SOURCE_DIR" -ForegroundColor Green
    $fileCount = (Get-ChildItem -Path $SOURCE_DIR -Recurse -File).Count
    Write-Host "  ✓ Found $fileCount files" -ForegroundColor Green
} else {
    Write-Host "  ✗ ERROR: Source directory not found: $SOURCE_DIR" -ForegroundColor Red
    Write-Host "  Please update SOURCE_DIR in the script" -ForegroundColor Red
    exit 1
}

# Step 2: Check rsync availability
Write-Host "`n[2/5] Checking rsync..." -ForegroundColor Yellow
$rsyncPath = $null
$useWSL = $false

if (Get-Command rsync -ErrorAction SilentlyContinue) {
    $rsyncPath = "rsync"
    $rsyncVersion = & rsync --version 2>&1 | Select-Object -First 1
    Write-Host "  ✓ rsync found: $rsyncVersion" -ForegroundColor Green
} elseif (Get-Command wsl -ErrorAction SilentlyContinue) {
    Write-Host "  → Checking WSL for rsync..." -ForegroundColor Cyan
    $wslCheck = & wsl which rsync 2>&1
    if ($LASTEXITCODE -eq 0) {
        $rsyncPath = "wsl"
        $useWSL = $true
        $rsyncVersion = & wsl rsync --version 2>&1 | Select-Object -First 1
        Write-Host "  ✓ rsync found in WSL: $rsyncVersion" -ForegroundColor Green
    } else {
        Write-Host "  ✗ ERROR: rsync not found in WSL" -ForegroundColor Red
        Write-Host "  Install with: wsl sudo apt-get install rsync" -ForegroundColor Yellow
        exit 1
    }
} else {
    Write-Host "  ✗ ERROR: rsync not found" -ForegroundColor Red
    Write-Host "  Please install one of:" -ForegroundColor Yellow
    Write-Host "    - WSL: wsl --install" -ForegroundColor Yellow
    Write-Host "    - Git for Windows: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "    - Cygwin with rsync package" -ForegroundColor Yellow
    exit 1
}

# Step 3: Test SSH connection
Write-Host "`n[3/5] Testing SSH connection to Pi..." -ForegroundColor Yellow
if ($useWSL) {
    $sshTest = & wsl ssh -o ConnectTimeout=5 -o BatchMode=yes "${PI_USER}@${PI_HOST}" "echo OK" 2>&1
} else {
    $sshTest = & ssh -o ConnectTimeout=5 -o BatchMode=yes "${PI_USER}@${PI_HOST}" "echo OK" 2>&1
}

if ($LASTEXITCODE -eq 0 -and $sshTest -eq "OK") {
    Write-Host "  ✓ SSH connection successful" -ForegroundColor Green
} else {
    Write-Host "  ✗ SSH connection failed" -ForegroundColor Red
    Write-Host "  Error: $sshTest" -ForegroundColor Red
    Write-Host "`n  Troubleshooting:" -ForegroundColor Yellow
    Write-Host "    1. Verify Pi is online: ping $PI_HOST" -ForegroundColor Yellow
    Write-Host "    2. Test SSH manually: ssh ${PI_USER}@${PI_HOST}" -ForegroundColor Yellow
    Write-Host "    3. Setup SSH key: ssh-keygen, then ssh-copy-id ${PI_USER}@${PI_HOST}" -ForegroundColor Yellow
    Write-Host "    4. If prompted for password, you may need to setup SSH keys first" -ForegroundColor Yellow
    
    $continue = Read-Host "`n  Continue anyway? (y/n)"
    if ($continue -ne "y") {
        exit 1
    }
}

# Step 4: Check/create destination directory
Write-Host "`n[4/5] Checking destination directory..." -ForegroundColor Yellow
if ($useWSL) {
    $mkdirCmd = & wsl ssh "${PI_USER}@${PI_HOST}" "mkdir -p ${PI_DEST} && echo OK" 2>&1
} else {
    $mkdirCmd = & ssh "${PI_USER}@${PI_HOST}" "mkdir -p ${PI_DEST} && echo OK" 2>&1
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Destination directory ready: $PI_DEST" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Warning: Could not verify destination directory" -ForegroundColor Yellow
}

# Step 5: Sync files
Write-Host "`n[5/5] Syncing files..." -ForegroundColor Yellow
Write-Host "  Source: $SOURCE_DIR" -ForegroundColor Cyan
Write-Host "  Destination: $REMOTE" -ForegroundColor Cyan
Write-Host ""

# Rsync options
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

try {
    if ($useWSL) {
        # Convert Windows path to WSL path
        $wslSource = $SOURCE_DIR -replace '\\', '/' -replace '^([A-Z]):', { '/mnt/' + $_.Groups[1].Value.ToLower() }
        
        Write-Host "  WSL Source path: $wslSource" -ForegroundColor Gray
        Write-Host ""
        
        & wsl rsync $RSYNC_OPTIONS $wslSource $REMOTE
    } else {
        & rsync $RSYNC_OPTIONS $SOURCE_DIR $REMOTE
    }
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n=== ✓ Sync completed successfully ===" -ForegroundColor Green
    } else {
        Write-Host "`n=== ✗ Sync failed with error code: $LASTEXITCODE ===" -ForegroundColor Red
        Write-Host "`nCommon rsync error codes:" -ForegroundColor Yellow
        Write-Host "  1  = Syntax or usage error" -ForegroundColor Yellow
        Write-Host "  2  = Protocol incompatibility" -ForegroundColor Yellow
        Write-Host "  3  = Errors selecting input/output files" -ForegroundColor Yellow
        Write-Host "  5  = Error starting client-server protocol" -ForegroundColor Yellow
        Write-Host "  10 = Error in socket I/O" -ForegroundColor Yellow
        Write-Host "  12 = Error in rsync protocol data stream" -ForegroundColor Yellow
        Write-Host "  23 = Partial transfer due to error" -ForegroundColor Yellow
        exit $LASTEXITCODE
    }
} catch {
    Write-Host "`n=== ✗ Exception occurred ===" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}
