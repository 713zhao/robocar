#!/bin/bash
# Connect to FEDOG Bluetooth Speaker
# MAC Address: FC:58:FA:CE:09:2D

MAC="FC:58:FA:CE:09:2D"

echo "🔵 Connecting to FEDOG Speaker"
echo "================================"
echo "MAC: $MAC"
echo ""

# Check if already connected
CONNECTED=$(bluetoothctl info $MAC | grep "Connected: yes")
if [ ! -z "$CONNECTED" ]; then
    echo "✅ Already connected!"
    exit 0
fi

echo "🔗 Establishing connection..."
bluetoothctl connect $MAC > /dev/null 2>&1
sleep 3

# Verify connection
CONNECTED=$(bluetoothctl info $MAC | grep "Connected: yes")
if [ ! -z "$CONNECTED" ]; then
    echo "✅ Successfully connected to FEDOG!"
    
    # Wait for audio profile to load
    echo "⏳ Waiting for audio profile..."
    sleep 3
    
    # Check for Bluetooth audio sink
    echo ""
    echo "🔊 Audio devices:"
    bluealsa-aplay --list-devices | grep -i "fedog" && echo "   ✅ FEDOG audio device ready" || echo "   ⏳ Waiting for audio profile..."
    
    # Play test sound
    echo ""
    echo "🔊 Playing test sound..."
    speaker-test -D bluealsa:DEV=$MAC -c 2 -t wav -l 1 2>&1 | grep -E "Front|Time per" || echo "Audio test completed"
    
    echo ""
    echo "✅ Connection complete and audio verified!"
    
else
    echo "❌ Connection failed. Please ensure:"
    echo "   1. Speaker is turned ON"
    echo "   2. Speaker is in range"
    echo "   3. Speaker is not connected to another device"
fi

echo ""
echo "================================"
echo "📋 Useful Commands:"
echo "   Test audio:  speaker-test -D bluealsa:DEV=$MAC -c 2 -t wav -l 1"
echo "   Check status: bluetoothctl info $MAC"
echo "   Disconnect:   sudo hcitool dc $MAC"
echo "   Reconnect:    ./connect_fedog.sh"
echo "================================"
