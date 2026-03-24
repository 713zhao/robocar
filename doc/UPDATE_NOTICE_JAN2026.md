# 🔄 Documentation Update - January 2, 2026

## Critical Changes for Newer Raspberry Pi OS

### ⚠️ Important Updates

Two major changes have been made to reflect the current state of Raspberry Pi OS (Debian Trixie):

---

## 1. Camera Enable/Disable Removed from raspi-config

**What Changed:**
- Camera is now **enabled by default** on newer Raspberry Pi OS
- The camera enable/disable option has been **removed from raspi-config**
- No manual camera enabling is required

**Old Method (No Longer Works):**
```bash
❌ sudo raspi-config nonint do_camera 0
```

**New Method (No Action Needed):**
```bash
✅ Camera is enabled by default - nothing to do!
# Just install camera tools:
sudo apt install -y rpicam-apps
```

---

## 2. Commands Changed: libcamera → rpicam

**What Changed:**
- Command prefix changed from `libcamera-*` to `rpicam-*`
- Requires installation of `rpicam-apps` package

**Old Commands (Deprecated):**
```bash
❌ libcamera-hello --list-cameras
❌ libcamera-still -o test.jpg
```

**New Commands (Current):**
```bash
✅ rpicam-hello --list-cameras
✅ rpicam-still -o test.jpg
```

**Installation Required:**
```bash
sudo apt install -y rpicam-apps
```

---

## 📁 Files Updated

All documentation and scripts have been updated:

### Documentation Files:
1. ✅ **INSTALL_GUIDE_PI4.md** - Main installation guide
2. ✅ **SETUP_QUICK_LITE_REV13.md** - Quick start for your setup
3. ✅ **PI4_COMPATIBILITY_GUIDE.md** - Technical compatibility guide
4. ✅ **QUICK_START_PI4.md** - Quick start testing
5. ✅ **README.md** - Main project README
6. ✅ **COMMANDS_CHEATSHEET.md** - Command reference
7. ✅ **SETUP_WORKFLOW.md** - Setup workflow guide
8. ✅ **更新完成说明.md** - Update summary (CN/EN)

### Scripts:
1. ✅ **setup_pi4.sh** - Automated setup script
2. ✅ **test_pi4_camera.py** - Camera test script

---

## 🚀 What You Need to Do

### If You Haven't Installed Yet:
Follow the updated guides - everything is already correct!

### If You Already Installed:
Update your camera tools:

```bash
# Install new camera tools
sudo apt install -y rpicam-apps

# Test with new commands
rpicam-hello --list-cameras
rpicam-still -o test.jpg

# Update your system
sudo apt update && sudo apt full-upgrade -y
```

---

## 📋 Quick Reference

### Camera Commands (New):
```bash
# Install tools
sudo apt install -y rpicam-apps

# List cameras
rpicam-hello --list-cameras

# Capture photo
rpicam-still -o test.jpg

# Test for 5 seconds
rpicam-hello -t 5000
```

### Your Camera (Pi Camera Rev 1.3):
```bash
# Expected output:
# 0 : ov5647 [2592x1944] (/base/soc/i2c0mux/i2c@1/ov5647@36)
```

---

## ✅ Verification

Run this to verify everything works:

```bash
# 1. Check camera tools installed
which rpicam-hello

# 2. Check camera detected
rpicam-hello --list-cameras

# 3. Run Python test
cd ~/Projects/makerobo_code
python3 test_pi4_camera.py

# All should pass!
```

---

## 💡 Why These Changes?

### Camera Enable Removed:
- Raspberry Pi Foundation simplified camera setup
- Camera modules are now plug-and-play
- Reduces configuration complexity for users

### Command Name Change:
- Better naming convention (`rpicam` more descriptive)
- Aligns with Raspberry Pi branding
- Part of camera stack modernization

---

## 🆘 Troubleshooting

### "rpicam-hello: command not found"
```bash
sudo apt install -y rpicam-apps
```

### "Camera not detected"
```bash
# Check status
vcgencmd get_camera

# Check kernel detection
dmesg | grep ov5647

# Update system
sudo apt update && sudo apt full-upgrade -y
sudo reboot
```

### Old Scripts Breaking
Update any custom scripts that use:
- `libcamera-hello` → `rpicam-hello`
- `libcamera-still` → `rpicam-still`
- `libcamera-vid` → `rpicam-vid`

---

## 📚 Additional Resources

- **Official Raspberry Pi Camera Docs:** https://www.raspberrypi.com/documentation/computers/camera_software.html
- **rpicam-apps GitHub:** https://github.com/raspberrypi/rpicam-apps

---

**All documentation is now current for:**
- ✅ Raspberry Pi OS Lite (Debian Trixie)
- ✅ Raspberry Pi 4
- ✅ Pi Camera Rev 1.3 (OV5647)
- ✅ Latest rpicam-apps tools

**Happy coding! 🤖📷**
