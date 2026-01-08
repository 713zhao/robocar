#!/bin/bash
# Bluetooth Speaker Connection Script for Raspberry Pi

echo "🔵 Bluetooth Speaker Connection Helper"
echo "======================================="
echo ""

# Check if bluetoothctl is available
if ! command -v bluetoothctl &> /dev/null; then
    echo "❌ bluetoothctl not found. Installing..."
    sudo apt-get update
    sudo apt-get install -y bluez pulseaudio-module-bluetooth
fi

# Make sure Bluetooth is on
echo "📡 Turning on Bluetooth..."
sudo systemctl start bluetooth
sudo systemctl enable bluetooth

echo ""
echo "📋 Instructions:"
echo "1. Make sure your speaker is in PAIRING MODE"
echo "2. We'll scan for available devices"
echo "3. Select your speaker from the list"
echo "4. Pair and connect"
echo ""
read -p "Press Enter when your speaker is in pairing mode..."

echo ""
echo "🔍 Scanning for Bluetooth devices..."
echo "   (Scanning for 10 seconds...)"
echo ""

# Use bluetoothctl to scan
timeout 10s bluetoothctl --timeout 10 scan on &
SCAN_PID=$!

sleep 10

echo ""
echo "📱 Available devices:"
echo "===================="
bluetoothctl devices

echo ""
echo "💡 Copy the MAC address (XX:XX:XX:XX:XX:XX) of your speaker"
read -p "Enter speaker MAC address: " MAC_ADDRESS

if [ -z "$MAC_ADDRESS" ]; then
    echo "❌ No MAC address provided"
    exit 1
fi

echo ""
echo "🔗 Pairing with $MAC_ADDRESS..."
bluetoothctl pair $MAC_ADDRESS

echo ""
echo "🤝 Trusting device..."
bluetoothctl trust $MAC_ADDRESS

echo ""
echo "📡 Connecting..."
bluetoothctl connect $MAC_ADDRESS

echo ""
echo "======================================="
echo "✅ Connection complete!"
echo ""
echo "📋 Useful commands:"
echo "   Connect:    bluetoothctl connect $MAC_ADDRESS"
echo "   Disconnect: bluetoothctl disconnect $MAC_ADDRESS"
echo "   Info:       bluetoothctl info $MAC_ADDRESS"
echo ""
echo "🔊 To test audio:"
echo "   speaker-test -t wav -c 2"
echo "======================================="
