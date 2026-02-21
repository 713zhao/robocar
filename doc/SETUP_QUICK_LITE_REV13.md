# 🚀 Quick Setup - Pi OS Lite + Camera Rev 1.3

## Your Configuration
- **OS:** Raspberry Pi OS Lite (Debian Trixie, headless)
- **Camera:** Pi Camera Rev 1.3 (OV5647, 5MP)
- **Hardware:** Raspberry Pi 4

---

## ⚡ One-Command Setup

```bash
# SSH into your Pi, then run:
cd ~
mkdir -p Projects
cd Projects

# Copy your project files here, then:
chmod +x makerobo_code/setup_pi4.sh
./makerobo_code/setup_pi4.sh
```

---

## 🔍 Verify Your Camera

```bash
# Install camera tools first
sudo apt install -y rpicam-apps

# Should show "ov5647" (not imx219)
rpicam-hello --list-cameras

# Expected output:
# Available cameras:
# 0 : ov5647 [2592x1944] (/base/soc/i2c0mux/i2c@1/ov5647@36)

# Take test photo
rpicam-still -o test.jpg
ls -lh test.jpg

# Copy to your PC to view:
# scp pi@192.168.1.xxx:~/test.jpg .
```

**Note:** On newer Raspberry Pi OS (Trixie), camera is enabled by default.
No need to enable in raspi-config.

---

## 📓 Access Jupyter (Headless)

```bash
# On Pi (via SSH):
cd ~/Projects/makerobo_code
jupyter notebook --ip=0.0.0.0 --no-browser

# You'll see:
# [I] http://192.168.1.xxx:8888/?token=abc123...

# On your PC browser:
# Go to: http://[Pi-IP]:8888
# Paste the token
```

---

## 📷 Camera Rev 1.3 Best Settings

### In Your Notebooks:
```python
# Best for AI/CV (recommended):
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}
)

# Good quality, moderate speed:
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (1280, 720)}
)

# Full resolution (still images only):
config = picamera.create_still_configuration(
    main={"format": 'RGB888', "size": (2592, 1944)}
)
```

---

## 🐛 Troubleshooting

### Camera Not Detected?
```bash
# Install camera tools
sudo apt install -y rpicam-apps

# Check status
vcgencmd get_camera

# Check detection in kernel
dmesg | grep ov5647
# Should see: "ov5647 10-0036: Model ID 0x5647"

# Update system and reboot
sudo apt update && sudo apt full-upgrade -y
sudo reboot

# Note: Camera enable/disable removed from raspi-config on newer OS
# Camera is enabled by default
```

### Can't Access Jupyter?
```bash
# Find Pi's IP:
hostname -I

# Make sure you're using that IP in browser
# Example: http://192.168.1.100:8888

# Check Jupyter is running:
ps aux | grep jupyter
```

### Slow Performance?
```python
# Use smaller resolution in notebooks:
main={"format": 'RGB888', "size": (320, 240)}

# Camera Rev 1.3 works best at 640x480 for real-time CV
```

---

## 💡 Important Notes for OS Lite

✅ **No desktop** - all operations via SSH
✅ **No GUI tools** - use CLI only
✅ **Remote access required** - access Jupyter from PC
✅ **Lighter weight** - better performance for robot car
✅ **SSH must be enabled** - or you can't access the Pi

---

## 📚 Your Documentation Files

1. **[INSTALL_GUIDE_PI4.md](INSTALL_GUIDE_PI4.md)** ⭐ Updated for your setup
2. **[COMMANDS_CHEATSHEET.md](COMMANDS_CHEATSHEET.md)** - Quick commands
3. **[QUICK_START_PI4.md](QUICK_START_PI4.md)** - Testing guide

---

## ✅ Quick Test

```bash
# 1. Camera test
python3 test_pi4_camera.py

# 2. Start Jupyter
jupyter notebook --ip=0.0.0.0 --no-browser

# 3. Open in PC browser:
# http://[Pi-IP]:8888

# 4. Run first notebook:
# AI Code/2.在OpenCV中调用CSI摄像头.ipynb
```

---

**Happy Building! 🤖📷**
