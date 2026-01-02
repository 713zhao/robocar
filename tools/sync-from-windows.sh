#!/bin/bash
# Sync files FROM Windows machine TO Raspberry Pi
# Run this script ON the Raspberry Pi
# Usage: ./sync-from-windows.sh

# Configuration
WINDOWS_USER="YourWindowsUsername"  # Change this to your Windows username
WINDOWS_HOST="192.168.18.XXX"       # Change this to your Windows machine IP
WINDOWS_PATH="/c/Projects/sw.sys.swp.linux/"  # Path in SSH/SFTP format
PI_DEST="/home/eric/sw.sys.swp.linux"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}=== Syncing files from Windows to Raspberry Pi ===${NC}"
echo -e "${YELLOW}Source: ${WINDOWS_USER}@${WINDOWS_HOST}:${WINDOWS_PATH}${NC}"
echo -e "${YELLOW}Destination: ${PI_DEST}${NC}"
echo ""

# Check if rsync is installed
if ! command -v rsync &> /dev/null; then
    echo -e "${RED}ERROR: rsync is not installed${NC}"
    echo -e "${YELLOW}Install it with: sudo apt-get install rsync${NC}"
    exit 1
fi

# Check if destination directory exists, create if not
if [ ! -d "$PI_DEST" ]; then
    echo -e "${GREEN}Creating destination directory...${NC}"
    mkdir -p "$PI_DEST"
fi

# Test connection
echo -e "${GREEN}Testing connection to Windows machine...${NC}"
echo -e "${YELLOW}You will be prompted for your Windows password...${NC}"
echo ""

ssh -o ConnectTimeout=10 "${WINDOWS_USER}@${WINDOWS_HOST}" "echo OK" > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo -e "${RED}ERROR: Cannot connect to ${WINDOWS_USER}@${WINDOWS_HOST}${NC}"
    echo ""
    echo -e "${YELLOW}Please ensure:${NC}"
    echo -e "${YELLOW}  1. Windows machine is powered on and accessible${NC}"
    echo -e "${YELLOW}  2. OpenSSH Server is running on Windows${NC}"
    echo -e "${YELLOW}     (Settings > Apps > Optional Features > OpenSSH Server)${NC}"
    echo -e "${YELLOW}  3. Windows Firewall allows SSH (port 22)${NC}"
    echo ""
    echo -e "${YELLOW}To install OpenSSH Server on Windows, run in PowerShell as Admin:${NC}"
    echo -e "${YELLOW}  Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0${NC}"
    echo -e "${YELLOW}  Start-Service sshd${NC}"
    echo -e "${YELLOW}  Set-Service -Name sshd -StartupType 'Automatic'${NC}"
    exit 1
fi

echo -e "${GREEN}Connection successful!${NC}"
echo ""

# Sync files using rsync
echo -e "${GREEN}Syncing files...${NC}"
echo -e "${YELLOW}(You may be prompted for password again)${NC}"
echo ""

rsync -avzh --progress --delete \
    --exclude='.git/' \
    --exclude='.vscode/' \
    --exclude='node_modules/' \
    --exclude='build/' \
    --exclude='*.o' \
    --exclude='*.exe' \
    --exclude='__pycache__/' \
    --exclude='*.pyc' \
    --exclude='.DS_Store' \
    "${WINDOWS_USER}@${WINDOWS_HOST}:${WINDOWS_PATH}" "$PI_DEST/"

if [ $? -eq 0 ]; then
    echo ""
    echo -e "${GREEN}=== Sync completed successfully ===${NC}"
    exit 0
else
    echo ""
    echo -e "${RED}=== Sync failed ===${NC}"
    exit 1
fi
