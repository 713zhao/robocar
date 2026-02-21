#!/bin/bash
################################################################################
# Generic Bluetooth Speaker Connection Script
# Platform: Raspberry Pi 4 (ARM64)
# OS: Debian Bookworm Lite 64-bit
# Purpose: Scan, pair, trust, and connect to any Bluetooth audio device
################################################################################
#
# REQUIRED SOFTWARE:
# ==================
# bluez                          - Bluetooth daemon
# bluez-alsa-utils               - A2DP audio support
# libasound2-plugin-bluez        - ALSA plugin for Bluetooth
# pulseaudio                     - Audio daemon
# alsa-utils                     - ALSA tools
#
# INSTALLATION:
# ==============
# sudo apt-get install -y bluez bluez-alsa-utils libasound2-plugin-bluez alsa-utils
#
# SYSTEM CONFIGURATION:
# ====================
# 1. Enable Bluetooth Experimental Features:
#    Edit /etc/bluetooth/main.conf:
#    Uncomment: Experimental = true
#
# 2. Enable Services:
#    sudo systemctl enable bluealsa
#    sudo systemctl enable bluetooth
#
# WHAT THIS SCRIPT DOES:
# ======================
# ✓ Unblocks Bluetooth (rfkill)
# ✓ Starts BlueALSA service
# ✓ Restarts Bluetooth daemon
# ✓ Powers on Bluetooth controller
# ✓ Scans for all available Bluetooth devices
# ✓ Displays available devices with numbering
# ✓ Allows user to select device
# ✓ Pairs with selected device
# ✓ Trusts device for auto-reconnection
# ✓ Establishes A2DP audio connection
# ✓ Verifies connection status
# ✓ Tests audio playback
#
################################################################################

echo "🔵 Bluetooth Speaker Connection Tool"
echo "====================================="
echo ""

# Unblock Bluetooth
echo "🔓 Unblocking Bluetooth..."
sudo rfkill unblock bluetooth 2>/dev/null

# Start BlueALSA service (essential for A2DP audio!)
echo "🚀 Starting BlueALSA service..."
sudo systemctl start bluealsa
sleep 2

# Restart Bluetooth service
echo "🔄 Restarting Bluetooth..."
sudo systemctl restart bluetooth
sleep 3

# Power on Bluetooth
echo "📡 Powering on Bluetooth controller..."
echo "power on" | bluetoothctl > /dev/null 2>&1
sleep 1

# Start scanning
echo ""
echo "🔍 Scanning for Bluetooth devices..."
echo "   (Scanning for 12 seconds...)"
echo ""

# Run scan in background
{
    sleep 1
    echo "scan on"
    sleep 12
    echo "scan off"
    sleep 1
    echo "exit"
} | bluetoothctl > /dev/null 2>&1 &
SCAN_PID=$!

# Wait for scan to complete
sleep 13

echo ""
echo "📱 Available Bluetooth Devices:"
echo "================================"

# Get list of devices and display with numbering
DEVICES=$(bluetoothctl devices | grep -v "Device")

if [ -z "$DEVICES" ]; then
    echo "❌ No Bluetooth devices found!"
    echo ""
    echo "💡 Make sure your device is:"
    echo "   1. Powered ON"
    echo "   2. In PAIRING/DISCOVERY mode (usually hold button 3-5 seconds)"
    echo "   3. Within range (10+ meters typically)"
    echo ""
    exit 1
fi

# Display devices with numbering
DEVICE_ARRAY=()
INDEX=1
while IFS= read -r line; do
    MAC=$(echo "$line" | awk '{print $2}')
    NAME=$(echo "$line" | cut -d' ' -f3-)
    echo "$INDEX) $NAME [$MAC]"
    DEVICE_ARRAY+=("$MAC")
    INDEX=$((INDEX + 1))
done <<< "$DEVICES"

echo ""
echo "================================"

# Get user selection
read -p "Enter device number (1-${#DEVICE_ARRAY[@]}): " SELECTION

# Validate selection
if ! [[ "$SELECTION" =~ ^[0-9]+$ ]] || [ "$SELECTION" -lt 1 ] || [ "$SELECTION" -gt "${#DEVICE_ARRAY[@]}" ]; then
    echo "❌ Invalid selection"
    exit 1
fi

# Get selected MAC address
MAC_ADDRESS=${DEVICE_ARRAY[$((SELECTION - 1))]}
DEVICE_NAME=$(bluetoothctl devices | grep "$MAC_ADDRESS" | cut -d' ' -f3-)

echo ""
echo "📡 Selected Device: $DEVICE_NAME [$MAC_ADDRESS]"
echo ""

# Connection process
echo "🔗 Pairing with device..."
{
    sleep 1
    echo "agent on"
    sleep 1
    echo "default-agent"
    sleep 1
    echo "pair $MAC_ADDRESS"
    sleep 5
    echo "exit"
} | bluetoothctl > /dev/null 2>&1

sleep 2

echo "🤝 Trusting device..."
{
    sleep 1
    echo "trust $MAC_ADDRESS"
    sleep 1
    echo "exit"
} | bluetoothctl > /dev/null 2>&1

sleep 1

echo "📡 Connecting..."
{
    sleep 1
    echo "connect $MAC_ADDRESS"
    sleep 3
    echo "exit"
} | bluetoothctl > /dev/null 2>&1

sleep 2

# Check connection status
echo ""
echo "📊 Connection Status:"
echo "===================="
if echo -e "info $MAC_ADDRESS\nexit" | bluetoothctl 2>/dev/null | grep -q "Connected: yes"; then
    echo "✅ Device successfully connected!"
else
    echo "⚠️  Connection status unknown (may still be initializing)"
fi

echo ""
echo "🔊 Available BlueALSA Audio Devices:"
bluealsa-aplay --list-devices

echo ""
echo "===================="
echo "✅ Connection Complete!"
echo "===================="

# Audio test
read -p "Test audio playback? (y/n): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "🧪 Testing audio (3 seconds)..."
    sleep 1
    
    # Try to play test sound
    if timeout 4 aplay -D bluealsa:DEV=$MAC_ADDRESS /usr/share/sounds/alsa/Front_Center.wav > /dev/null 2>&1; then
        echo "✅ Audio played successfully!"
        echo ""
        echo "If you heard audio: Great! Your device is working."
        echo "If you heard nothing: Check device volume and speaker settings."
    else
        echo "⚠️  Audio command completed"
        echo "If you heard audio: Success!"
        echo "If not, check device volume/settings."
    fi
fi

echo ""
echo "🎵 Useful Commands:"
echo "  Connect:    bluetoothctl connect $MAC_ADDRESS"
echo "  Disconnect: bluetoothctl disconnect $MAC_ADDRESS"
echo "  Info:       bluetoothctl info $MAC_ADDRESS"
echo ""
echo "🔊 Play audio:"
echo "  aplay -D bluealsa:DEV=$MAC_ADDRESS /path/to/audio.wav"
echo ""
echo "📋 List connected devices:"
echo "  bluetoothctl devices Connected"
echo ""
