#!/usr/bin/env python3
"""
Dual Audio Management for Raspberry Pi Robot
Manages Bluetooth speaker (FEDOG) + USB speaker simultaneously

Usage:
    from audio_manager import AudioManager
    
    audio = AudioManager()
    audio.switch_to_bluetooth()  # Use Bluetooth
    audio.switch_to_usb()        # Use USB speaker
    audio.play_sound("file.wav") # Play to current default
    audio.test_speaker()         # Test current speaker
"""

import subprocess
import os
import sys
from pathlib import Path

class AudioManager:
    """Manage dual Bluetooth + USB audio on Raspberry Pi"""
    
    def __init__(self):
        self.asound_path = Path.home() / ".asoundrc"
        self.bt_device = None
        self.usb_device = None
        self.current_device = None
        self.detect_devices()
    
    def detect_devices(self):
        """Detect connected Bluetooth and USB audio devices"""
        # Detect Bluetooth
        try:
            result = subprocess.run(
                ["bluetoothctl", "devices", "Connected"],
                capture_output=True, text=True, timeout=5
            )
            lines = result.stdout.strip().split('\n')
            if lines and lines[0]:
                self.bt_device = lines[0].split()[1]
        except:
            pass
        
        # Detect USB
        try:
            result = subprocess.run(
                ["aplay", "-l"],
                capture_output=True, text=True, timeout=5
            )
            for line in result.stdout.split('\n'):
                if 'usb' in line.lower() and 'hdmi' not in line.lower():
                    # Extract card number
                    if 'card' in line:
                        card = line.split('card')[1].split(':')[0].strip()
                        self.usb_device = f"hw:{card}"
                    break
        except:
            pass
    
    def switch_to_bluetooth(self):
        """Switch default audio to Bluetooth speaker"""
        if not self.bt_device:
            print("❌ No Bluetooth device found")
            return False
        
        config = f"""# Bluetooth Audio Device
defaults.bluealsa.interface "hci0"
defaults.bluealsa.device "{self.bt_device}"

pcm.!default {{
    type asym
    playback.pcm "playback"
    capture.pcm "capture"
}}

pcm.playback {{
    type plug
    slave {{
        pcm "bluealsa:DEV={self.bt_device},PROFILE=a2dp"
    }}
}}

pcm.capture {{
    type plug
    slave {{
        pcm "default"
    }}
}}

ctl.!default {{
    type bluealsa
}}
"""
        
        try:
            self.asound_path.write_text(config)
            self.current_device = f"Bluetooth: {self.bt_device}"
            print(f"✅ Switched to Bluetooth: {self.bt_device}")
            return True
        except Exception as e:
            print(f"❌ Failed to switch: {e}")
            return False
    
    def switch_to_usb(self):
        """Switch default audio to USB speaker"""
        if not self.usb_device:
            print("❌ No USB device found")
            return False
        
        card = self.usb_device.split(':')[1]
        
        config = f"""# USB Audio Device
defaults.pcm.!card {card}
defaults.ctl.!card {card}

pcm.!default {{
    type asym
    playback.pcm "playback"
    capture.pcm "capture"
}}

pcm.playback {{
    type plug
    slave {{
        pcm "hw:{card}"
    }}
}}

pcm.capture {{
    type plug
    slave {{
        pcm "default"
    }}
}}
"""
        
        try:
            self.asound_path.write_text(config)
            self.current_device = f"USB: {self.usb_device}"
            print(f"✅ Switched to USB: {self.usb_device}")
            return True
        except Exception as e:
            print(f"❌ Failed to switch: {e}")
            return False
    
    def play_sound(self, filepath, device=None):
        """Play audio file to specified device"""
        if not os.path.exists(filepath):
            print(f"❌ File not found: {filepath}")
            return False
        
        try:
            if device == "bluetooth" and self.bt_device:
                cmd = ["aplay", "-D", f"bluealsa:DEV={self.bt_device}", filepath]
            elif device == "usb" and self.usb_device:
                cmd = ["aplay", "-D", self.usb_device, filepath]
            else:
                # Use default
                cmd = ["aplay", filepath]
            
            subprocess.run(cmd, check=True, timeout=300)
            print(f"✅ Played: {filepath}")
            return True
        except Exception as e:
            print(f"❌ Play failed: {e}")
            return False
    
    def test_speaker(self, device=None):
        """Test speaker with audio beep"""
        test_file = "/usr/share/sounds/alsa/Front_Center.wav"
        
        if not os.path.exists(test_file):
            print(f"❌ Test file not found: {test_file}")
            return False
        
        print("🎵 Testing audio (3 seconds)...")
        
        try:
            if device == "bluetooth" and self.bt_device:
                cmd = ["aplay", "-D", f"bluealsa:DEV={self.bt_device}", test_file]
                device_name = f"Bluetooth: {self.bt_device}"
            elif device == "usb" and self.usb_device:
                cmd = ["aplay", "-D", self.usb_device, test_file]
                device_name = f"USB: {self.usb_device}"
            else:
                cmd = ["aplay", test_file]
                device_name = "Default"
            
            subprocess.run(cmd, timeout=5)
            print(f"✅ Test complete on {device_name}")
            return True
        except subprocess.TimeoutExpired:
            print("⚠️  Test audio completed (may be playing...")
            return True
        except Exception as e:
            print(f"❌ Test failed: {e}")
            return False
    
    def set_volume(self, percent, device=None):
        """Set volume for audio device (0-100)"""
        if not 0 <= percent <= 100:
            print("❌ Volume must be 0-100")
            return False
        
        try:
            if device == "usb" and self.usb_device:
                card = self.usb_device.split(':')[1]
                subprocess.run(
                    ["amixer", "-c", card, "set", "Master", f"{percent}%"],
                    check=True
                )
            else:
                # Set master volume
                subprocess.run(
                    ["amixer", "set", "Master", f"{percent}%"],
                    check=True
                )
            
            print(f"✅ Volume set to {percent}%")
            return True
        except Exception as e:
            print(f"❌ Volume control failed: {e}")
            return False
    
    def status(self):
        """Print current audio status"""
        print("\n📊 Audio Device Status:")
        print("=" * 40)
        
        if self.bt_device:
            print(f"🔵 Bluetooth: {self.bt_device} ✅")
        else:
            print(f"🔵 Bluetooth: Not connected ❌")
        
        if self.usb_device:
            print(f"🔌 USB: {self.usb_device} ✅")
        else:
            print(f"🔌 USB: Not detected ❌")
        
        if self.current_device:
            print(f"▶️  Current: {self.current_device}")
        
        print("=" * 40 + "\n")
    
    def get_devices(self):
        """Return detected devices as dict"""
        return {
            "bluetooth": self.bt_device,
            "usb": self.usb_device,
            "current": self.current_device
        }


def main():
    """Interactive audio management"""
    audio = AudioManager()
    
    while True:
        print("\n🎵 Audio Manager Menu")
        print("=" * 40)
        print("1) Status")
        print("2) Switch to Bluetooth")
        print("3) Switch to USB")
        print("4) Test Bluetooth")
        print("5) Test USB")
        print("6) Play audio file")
        print("7) Set volume")
        print("0) Exit")
        print("=" * 40)
        
        choice = input("Select: ").strip()
        
        if choice == "1":
            audio.status()
        elif choice == "2":
            audio.switch_to_bluetooth()
        elif choice == "3":
            audio.switch_to_usb()
        elif choice == "4":
            audio.test_speaker("bluetooth")
        elif choice == "5":
            audio.test_speaker("usb")
        elif choice == "6":
            filepath = input("File path: ").strip()
            audio.play_sound(filepath)
        elif choice == "7":
            device = input("Device (bluetooth/usb/default): ").strip().lower()
            volume = int(input("Volume (0-100): ").strip())
            audio.set_volume(volume, device if device in ["bluetooth", "usb"] else None)
        elif choice == "0":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid option")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Command line usage
        audio = AudioManager()
        
        if sys.argv[1] == "status":
            audio.status()
        elif sys.argv[1] == "bluetooth":
            audio.switch_to_bluetooth()
        elif sys.argv[1] == "usb":
            audio.switch_to_usb()
        elif sys.argv[1] == "test":
            device = sys.argv[2] if len(sys.argv) > 2 else None
            audio.test_speaker(device)
        elif sys.argv[1] == "play":
            filepath = sys.argv[2]
            device = sys.argv[3] if len(sys.argv) > 3 else None
            audio.play_sound(filepath, device)
        elif sys.argv[1] == "volume":
            volume = int(sys.argv[2])
            device = sys.argv[3] if len(sys.argv) > 3 else None
            audio.set_volume(volume, device)
        else:
            print("Usage: audio_manager.py [status|bluetooth|usb|test|play|volume]")
    else:
        # Interactive mode
        main()
