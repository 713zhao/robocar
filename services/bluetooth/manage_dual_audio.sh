#!/bin/bash
################################################################################
# Dual Audio Management Script
# Raspberry Pi 4 - Bluetooth + USB Speaker Management
# Purpose: Manage both Bluetooth speaker (FEDOG) and USB speaker simultaneously
################################################################################
#
# SETUP REQUIRED:
# ===============
# 1. Bluetooth Speaker (FEDOG):
#    - Run: ./connect_fedog_audio.sh
#
# 2. USB Speaker:
#    - Plug in USB speaker to Raspberry Pi
#    - Install alsa-utils: sudo apt-get install -y alsa-utils
#    - Identify USB device: aplay -l
#
# WHAT THIS SCRIPT DOES:
# =======================
# ✓ Lists all available audio devices
# ✓ Shows current default output
# ✓ Switch audio output to Bluetooth speaker
# ✓ Switch audio output to USB speaker
# ✓ Test each speaker independently
# ✓ Play audio to specific speaker
# ✓ Manage volume for each speaker
#
################################################################################

##############################################################################
# FUNCTIONS
##############################################################################

show_menu() {
    echo ""
    echo "╔═══════════════════════════════════════════╗"
    echo "║  Dual Audio Management - Bluetooth + USB  ║"
    echo "╚═══════════════════════════════════════════╝"
    echo ""
    echo "1) List available audio devices"
    echo "2) Show current audio configuration"
    echo "3) Test Bluetooth speaker (FEDOG)"
    echo "4) Test USB speaker"
    echo "5) Switch default to Bluetooth speaker"
    echo "6) Switch default to USB speaker"
    echo "7) Play audio to Bluetooth speaker"
    echo "8) Play audio to USB speaker"
    echo "9) Set Bluetooth speaker volume"
    echo "10) Set USB speaker volume"
    echo "11) Connect/Reconnect Bluetooth device"
    echo "0) Exit"
    echo ""
    read -p "Select option: " CHOICE
}

list_devices() {
    echo ""
    echo "📱 Available Audio Devices:"
    echo "==========================="
    echo ""
    echo "🔊 ALSA Devices:"
    aplay -l | grep -E "card|device"
    
    echo ""
    echo "🔵 Bluetooth Devices:"
    bluealsa-aplay --list-devices 2>/dev/null || echo "   (No Bluetooth devices connected)"
}

show_config() {
    echo ""
    echo "📊 Current Audio Configuration:"
    echo "==============================="
    
    # Get default ALSA device
    echo ""
    echo "🔊 ALSA Default Device:"
    DEFAULT=$(cat ~/.asoundrc 2>/dev/null | grep -A 10 "defaults.pcm" | head -3)
    if [ -z "$DEFAULT" ]; then
        echo "   Default ALSA configuration (no custom .asoundrc)"
        aplay -l | head -3
    else
        echo "$DEFAULT"
    fi
    
    # Get Bluetooth status
    echo ""
    echo "🔵 Bluetooth Speaker Status:"
    if command -v bluetoothctl &> /dev/null; then
        CONNECTED=$(bluetoothctl devices Connected 2>/dev/null)
        if [ -z "$CONNECTED" ]; then
            echo "   ❌ No Bluetooth devices connected"
        else
            echo "$CONNECTED" | awk '{print "   ✅ " $0}'
        fi
    fi
    
    # Get USB device status
    echo ""
    echo "🔌 USB Devices:"
    lsusb 2>/dev/null | grep -i "audio" && echo "   ✅ USB audio device detected" || echo "   ❌ No USB audio device"
}

test_bluetooth() {
    echo ""
    echo "🧪 Testing Bluetooth Speaker..."
    
    # Get connected Bluetooth device
    BT_DEVICE=$(bluetoothctl devices Connected 2>/dev/null | head -1 | awk '{print $2}')
    
    if [ -z "$BT_DEVICE" ]; then
        echo "❌ No Bluetooth device connected"
        echo "   Run option 11 to connect device"
        return 1
    fi
    
    echo "📡 Device: $BT_DEVICE"
    echo "🎵 Playing test audio (3 seconds)..."
    
    if timeout 4 aplay -D bluealsa:DEV=$BT_DEVICE /usr/share/sounds/alsa/Front_Center.wav > /dev/null 2>&1; then
        echo "✅ Test audio sent successfully!"
        echo ""
        echo "If you heard audio:"
        echo "  ✅ Bluetooth speaker is working"
        echo ""
        echo "If you heard nothing:"
        echo "  • Check FEDOG speaker is POWERED ON"
        echo "  • Check FEDOG speaker VOLUME is UP"
        echo "  • Check FEDOG is in SPEAKER mode (not microphone)"
    else
        echo "⚠️  Audio command completed"
        echo "Check speaker settings and try again"
    fi
}

test_usb() {
    echo ""
    echo "🧪 Testing USB Speaker..."
    
    # Find USB device
    USB_DEVICE=$(aplay -l | grep -i "usb\|audio" | grep -v "HDMI\|bcm" | head -1 | grep -oE "card [0-9]+" | awk '{print $2}')
    
    if [ -z "$USB_DEVICE" ]; then
        echo "❌ No USB audio device found"
        echo "   Make sure USB speaker is plugged in"
        return 1
    fi
    
    echo "🔌 USB Device: hw:$USB_DEVICE"
    echo "🎵 Playing test audio (3 seconds)..."
    
    if timeout 4 aplay -D hw:$USB_DEVICE /usr/share/sounds/alsa/Front_Center.wav > /dev/null 2>&1; then
        echo "✅ Test audio sent successfully!"
        echo "   USB speaker is working"
    else
        echo "⚠️  Audio command completed"
        echo "   Check speaker is powered on and plugged in"
    fi
}

switch_to_bluetooth() {
    echo ""
    echo "🔄 Switching to Bluetooth Speaker..."
    
    BT_DEVICE=$(bluetoothctl devices Connected 2>/dev/null | head -1 | awk '{print $2}')
    
    if [ -z "$BT_DEVICE" ]; then
        echo "❌ No Bluetooth device connected"
        return 1
    fi
    
    # Create .asoundrc
    cat > ~/.asoundrc << EOF
# Bluetooth Audio Device
defaults.bluealsa.interface "hci0"
defaults.bluealsa.device "$BT_DEVICE"

pcm.!default {
    type asym
    playback.pcm "playback"
    capture.pcm "capture"
}

pcm.playback {
    type plug
    slave {
        pcm "bluealsa:DEV=$BT_DEVICE,PROFILE=a2dp"
    }
}

pcm.capture {
    type plug
    slave {
        pcm "default"
    }
}

ctl.!default {
    type bluealsa
}
EOF
    
    echo "✅ Default audio switched to Bluetooth: $BT_DEVICE"
    echo "   All audio will now play through Bluetooth speaker"
}

switch_to_usb() {
    echo ""
    echo "🔄 Switching to USB Speaker..."
    
    USB_DEVICE=$(aplay -l | grep -i "usb" | grep -v "HDMI" | head -1 | grep -oE "card [0-9]+" | awk '{print $2}')
    
    if [ -z "$USB_DEVICE" ]; then
        echo "❌ No USB audio device found"
        return 1
    fi
    
    # Create .asoundrc
    cat > ~/.asoundrc << EOF
# USB Audio Device
defaults.pcm.!card $USB_DEVICE
defaults.ctl.!card $USB_DEVICE

pcm.!default {
    type asym
    playback.pcm "playback"
    capture.pcm "capture"
}

pcm.playback {
    type plug
    slave {
        pcm "hw:$USB_DEVICE"
    }
}

pcm.capture {
    type plug
    slave {
        pcm "default"
    }
}
EOF
    
    echo "✅ Default audio switched to USB: hw:$USB_DEVICE"
    echo "   All audio will now play through USB speaker"
}

play_to_bluetooth() {
    echo ""
    read -p "Enter audio file path: " AUDIO_FILE
    
    if [ ! -f "$AUDIO_FILE" ]; then
        echo "❌ File not found: $AUDIO_FILE"
        return 1
    fi
    
    BT_DEVICE=$(bluetoothctl devices Connected 2>/dev/null | head -1 | awk '{print $2}')
    
    if [ -z "$BT_DEVICE" ]; then
        echo "❌ No Bluetooth device connected"
        return 1
    fi
    
    echo "🎵 Playing to Bluetooth speaker: $BT_DEVICE"
    aplay -D bluealsa:DEV=$BT_DEVICE "$AUDIO_FILE"
}

play_to_usb() {
    echo ""
    read -p "Enter audio file path: " AUDIO_FILE
    
    if [ ! -f "$AUDIO_FILE" ]; then
        echo "❌ File not found: $AUDIO_FILE"
        return 1
    fi
    
    USB_DEVICE=$(aplay -l | grep -i "usb" | grep -v "HDMI" | head -1 | grep -oE "card [0-9]+" | awk '{print $2}')
    
    if [ -z "$USB_DEVICE" ]; then
        echo "❌ No USB audio device found"
        return 1
    fi
    
    echo "🎵 Playing to USB speaker: hw:$USB_DEVICE"
    aplay -D hw:$USB_DEVICE "$AUDIO_FILE"
}

set_bt_volume() {
    echo ""
    BT_DEVICE=$(bluetoothctl devices Connected 2>/dev/null | head -1 | awk '{print $2}')
    
    if [ -z "$BT_DEVICE" ]; then
        echo "❌ No Bluetooth device connected"
        return 1
    fi
    
    echo "🔊 Bluetooth Speaker Volume Control"
    echo "🔵 Device: $BT_DEVICE"
    echo ""
    read -p "Enter volume (0-100): " VOLUME
    
    if ! [[ "$VOLUME" =~ ^[0-9]+$ ]] || [ "$VOLUME" -gt 100 ]; then
        echo "❌ Invalid volume"
        return 1
    fi
    
    # Set via amixer (system volume)
    amixer set Master playback $VOLUME% 2>/dev/null
    
    echo "✅ Volume set to $VOLUME%"
}

set_usb_volume() {
    echo ""
    echo "🔊 USB Speaker Volume Control"
    
    USB_DEVICE=$(aplay -l | grep -i "usb" | grep -v "HDMI" | head -1 | grep -oE "card [0-9]+" | awk '{print $2}')
    
    if [ -z "$USB_DEVICE" ]; then
        echo "❌ No USB audio device found"
        return 1
    fi
    
    echo "🔌 Device: hw:$USB_DEVICE"
    echo ""
    read -p "Enter volume (0-100): " VOLUME
    
    if ! [[ "$VOLUME" =~ ^[0-9]+$ ]] || [ "$VOLUME" -gt 100 ]; then
        echo "❌ Invalid volume"
        return 1
    fi
    
    amixer -c $USB_DEVICE set Master playback $VOLUME% 2>/dev/null
    
    echo "✅ Volume set to $VOLUME%"
}

reconnect_bluetooth() {
    echo ""
    echo "🔄 Bluetooth Connection Manager"
    echo "================================"
    echo ""
    echo "1) Connect to FEDOG speaker (scripted)"
    echo "2) Quick device scanner"
    echo "3) Manual connection"
    echo ""
    read -p "Select option: " BT_CHOICE
    
    case $BT_CHOICE in
        1)
            # Check if FEDOG script exists
            if [ -f "./connect_fedog_audio.sh" ]; then
                bash ./connect_fedog_audio.sh
            else
                echo "❌ connect_fedog_audio.sh not found"
                echo "   Run from services/ directory"
            fi
            ;;
        2)
            bash ./connect_bluetooth_speaker.sh
            ;;
        3)
            echo ""
            read -p "Enter device MAC address: " MAC
            echo "Connecting to $MAC..."
            bluetoothctl connect $MAC
            ;;
        *)
            echo "❌ Invalid option"
            ;;
    esac
}

##############################################################################
# MAIN LOOP
##############################################################################

echo ""
echo "╔════════════════════════════════════════════════╗"
echo "║  Dual Audio Management - Starting Up...       ║"
echo "╚════════════════════════════════════════════════╝"

while true; do
    show_menu
    
    case $CHOICE in
        1) list_devices ;;
        2) show_config ;;
        3) test_bluetooth ;;
        4) test_usb ;;
        5) switch_to_bluetooth ;;
        6) switch_to_usb ;;
        7) play_to_bluetooth ;;
        8) play_to_usb ;;
        9) set_bt_volume ;;
        10) set_usb_volume ;;
        11) reconnect_bluetooth ;;
        0)
            echo ""
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo "❌ Invalid option"
            ;;
    esac
done
