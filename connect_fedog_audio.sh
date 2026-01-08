#!/bin/bash
# Proper A2DP Bluetooth connection for FEDOG speaker

MAC="FC:58:FA:CE:09:2D"

echo "🔵 Connecting FEDOG with A2DP Audio Profile"
echo "============================================"

# Kill any existing bluetoothctl processes
sudo killall bluetoothctl 2>/dev/null

# Restart Bluetooth service
echo "🔄 Restarting Bluetooth..."
sudo systemctl restart bluetooth
sleep 2

# Connect using bluetoothctl with proper sequencing
echo "🔗 Initiating connection..."
{
    sleep 1
    echo "power on"
    sleep 1
    echo "agent on"
    sleep 1
    echo "default-agent"
    sleep 1
    echo "scan on"
    sleep 15
    echo "scan off"
    sleep 1
    echo "connect $MAC"
    sleep 5
    echo "quit"
} | sudo bluetoothctl

sleep 3

# Check connection
echo ""
echo "📊 Connection Status:"
bluetoothctl info $MAC | grep -E "Name:|Connected:"

# List audio devices
echo ""
echo "🔊 Checking audio devices..."
bluealsa-aplay --list-devices

echo ""
echo "============================================"
echo "✅ Setup complete!"
echo ""
echo "Test audio with one of these:"
echo "  1. speaker-test -D bluealsa:DEV=$MAC -c 2 -t wav"
echo "  2. aplay -D bluealsa:DEV=$MAC /usr/share/sounds/alsa/Front_Center.wav"
echo "============================================"
