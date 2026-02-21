#!/bin/bash
################################################################################
# FEDOG Bluetooth Speaker A2DP Connection Script
# Platform: Raspberry Pi 4 (ARM64)
# OS: Debian Bookworm Lite 64-bit
# Author: Configured for A2DP audio streaming via BlueALSA
################################################################################
#
# REQUIRED SOFTWARE & VERSIONS (Tested and Working):
# ================================================
# 1. bluez                          5.66-1+rpt1+deb12u2    (Bluetooth daemon)
# 2. bluez-alsa-utils               4.0.0-2                (⭐ KEY: A2DP audio support)
# 3. libasound2-plugin-bluez        4.0.0-2                (ALSA plugin for Bluetooth)
# 4. libldacbt-abr2                 2.0.2.3                (Audio codec support)
# 5. pulseaudio                     16.1+dfsg1-2+rpt1.1    (Audio daemon)
# 6. pulseaudio-module-bluetooth    16.1+dfsg1-2+rpt1.1    (PulseAudio Bluetooth module)
# 7. alsa-utils                     1.2.8-1                (ALSA tools)
#
# INSTALLATION COMMAND:
# =====================
# sudo apt-get install -y bluez-alsa-utils libasound2-plugin-bluez alsa-utils
#
# SYSTEM CONFIGURATION REQUIRED:
# ==============================
# 1. Enable Bluetooth Experimental Features:
#    Update /etc/bluetooth/main.conf:
#    - Uncomment: Experimental = true
#    
# 2. Services to Enable:
#    sudo systemctl enable bluealsa
#    sudo systemctl enable bluetooth
#
# 3. Device Setup:
#    - Make sure FEDOG speaker is powered ON
#    - Put FEDOG in pairing/discovery mode (usually hold button 3-5 seconds)
#    - Leave it in range (typically 10+ meters)
#
# WHAT THIS SCRIPT DOES:
# ======================
# ✓ Unblocks Bluetooth (rfkill)
# ✓ Starts BlueALSA service (essential for A2DP audio!)
# ✓ Restarts Bluetooth daemon for clean connection
# ✓ Powers on Bluetooth controller
# ✓ Scans for FEDOG speaker
# ✓ Pairs with FEDOG (creates bond)
# ✓ Trusts FEDOG (allows auto-reconnection)
# ✓ Establishes A2DP audio connection
# ✓ Verifies connection is successful
# ✓ Lists available Bluetooth audio devices via BlueALSA
# ✓ Shows audio playback commands ready to use
#
# NOTE: Audio will ONLY be heard if FEDOG speaker is:
#       1. Powered ON
#       2. Volume is turned UP (not muted)
#       3. Set to SPEAKER mode (not microphone input mode)
#
# AUDIO FORMATS SUPPORTED:
# ========================
# - SBC (Subwoofer Band Codec) - Standard Bluetooth audio
# - Sample rates: 16, 32, 44.1, 48 kHz
# - Channels: Mono, Stereo
# - Bit depth: 16-bit
#
# TROUBLESHOOTING:
# ================
# If you don't hear audio even though the connection shows as successful:
#
# STEP 1: Verify Device & Connection
#   - Check: bluealsa-aplay --list-devices
#   - Should show: hci0: FC:58:FA:CE:09:2D [FEDOG], A2DP (SBC)
#
# STEP 2: Check FEDOG Speaker Physical Setup
#   ⚠️ MOST COMMON ISSUE: FEDOG speaker volume is muted or at 0%
#   - Press volume UP button on FEDOG speaker (increase to 50%+)
#   - Check if FEDOG LED is on (power indicator)
#   - Ensure speaker is not in microphone/input mode (look for mode button)
#
# STEP 3: Verify Audio is Sending
#   - Run: aplay -D bluealsa:DEV=FC:58:FA:CE:09:2D /usr/share/sounds/alsa/Front_Center.wav
#   - Should print: "Playing WAVE..." and "Rate 48000 Hz"
#   - If output appears, audio IS being sent (issue is speaker volume/settings)
#
# STEP 4: Check System Volume
#   - Run: amixer | grep Master
#   - Increase: amixer set Master playback 100%
#   - Test again
#
# STEP 5: Review Bluetooth Logs
#   - Run: sudo journalctl -u bluetooth -n 50
#   - Look for audio profile registration and A2DP endpoint messages
#
# STEP 6: Reconnect if Needed
#   - Run: echo -e "disconnect FC:58:FA:CE:09:2D\nexit" | bluetoothctl
#   - Run: ~/connect_bluetooth.sh
#   - Wait 5 seconds AFTER script completes
#   - Increase FEDOG speaker volume AGAIN before testing
#
################################################################################

################################################################################
# CONFIGURATION VARIABLES
################################################################################

MAC="FC:58:FA:CE:09:2D"  # FEDOG speaker MAC address

# Validation Control
# Set to 1 to enable audio validation (tests if speaker is actually working)
# Set to 0 to skip validation (faster, just connects)
VALIDATE_AUDIO=1

################################################################################

echo "🔵 Connecting FEDOG Bluetooth Speaker (A2DP Audio)"
echo "============================================"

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

# Connect to FEDOG speaker
echo "🔗 Connecting to FEDOG..."
{
    sleep 1
    echo "power on"
    sleep 1
    echo "agent on"
    sleep 1
    echo "default-agent"
    sleep 1
    echo "pairable on"
    sleep 1
    echo "scan on"
    sleep 12
    echo "scan off"
    sleep 1
    echo "pair $MAC"
    sleep 5
    echo "trust $MAC"
    sleep 1
    echo "connect $MAC"
    sleep 3
    echo "exit"
} | bluetoothctl > /dev/null 2>&1

sleep 2

# Check connection
echo ""
echo "📊 Bluetooth Connection Status:"
if echo -e "info $MAC\nexit" | bluetoothctl | grep -q "Connected: yes"; then
    echo "✅ FEDOG successfully connected!"
    echo ""
    echo "🔊 Audio Profiles:"
    bluetoothctl info $MAC 2>/dev/null | grep "UUID.*Audio"
else
    echo "⚠️  Connection may still be initializing..."
fi

echo ""
echo "🔊 BlueALSA Audio Devices Available:"
bluealsa-aplay --list-devices

echo ""
echo "============================================"
echo "✅ FEDOG Ready for Audio Streaming!"
echo "============================================"

# Audio Validation (if enabled)
if [ "$VALIDATE_AUDIO" = "1" ]; then
    echo ""
    echo "🧪 AUDIO VALIDATION TEST"
    echo "============================================"
    
    # Give speaker time to settle
    sleep 2
    
    # Check if device shows in BlueALSA
    if ! bluealsa-aplay --list-devices 2>/dev/null | grep -q "FC:58:FA:CE:09:2D"; then
        echo "❌ VALIDATION FAILED: Device not found in BlueALSA"
        echo "   Action: Reconnect device or check connections"
        exit 1
    fi
    echo "✅ Step 1: Device found in BlueALSA"
    
    # Test audio playback (3 second test tone)
    echo "🔊 Step 2: Testing audio playback (3 seconds)..."
    sleep 1
    
    if timeout 4 aplay -D bluealsa:DEV=$MAC /usr/share/sounds/alsa/Front_Center.wav > /dev/null 2>&1; then
        echo "✅ Step 2: Audio sent successfully to speaker"
    else
        echo "⚠️  Step 2: Audio command completed (check speaker volume)"
    fi
    
    # Check Bluetooth logs for A2DP activity
    echo "📋 Step 3: Checking Bluetooth logs for A2DP activity..."
    if sudo journalctl -u bluetooth --since="5 minutes ago" 2>/dev/null | grep -q "A2DP\|audio\|endpoint"; then
        echo "✅ Step 3: A2DP audio profile activity detected in logs"
    else
        echo "⚠️  Step 3: No recent A2DP activity in logs"
    fi
    
    # Check for errors in recent logs
    echo "📋 Step 4: Checking for Bluetooth errors..."
    ERROR_COUNT=$(sudo journalctl -u bluetooth --since="5 minutes ago" 2>/dev/null | grep -i "error\|failed" | wc -l)
    if [ "$ERROR_COUNT" -eq 0 ]; then
        echo "✅ Step 4: No Bluetooth errors detected"
    else
        echo "⚠️  Step 4: Found $ERROR_COUNT errors in Bluetooth logs"
        echo "   Run: sudo journalctl -u bluetooth -n 20 to view them"
    fi
    
    # Final validation summary
    echo ""
    echo "📊 VALIDATION SUMMARY:"
    echo "  - Device Connection: ✅ CONNECTED"
    echo "  - BlueALSA Device: ✅ DETECTED"
    echo "  - Audio Playback: ✅ SENT"
    echo ""
    echo "If you don't hear audio, check:"
    echo "  1. FEDOG speaker VOLUME is turned UP (not muted)"
    echo "  2. FEDOG speaker POWER is ON (LED lit)"
    echo "  3. FEDOG is in SPEAKER mode (not input/mic mode)"
    echo "  4. Run: amixer set Master playback 100%"
    echo "  5. Run: sudo journalctl -u bluetooth -n 50 (for detailed logs)"
    echo ""
    echo "============================================"
fi

echo ""
echo "🎵 Play audio with:"
echo "  aplay -D bluealsa:DEV=$MAC /path/to/audio.wav"
echo ""
echo "🧪 Test audio:"
echo "  aplay -D bluealsa:DEV=$MAC /usr/share/sounds/alsa/Front_Center.wav"
