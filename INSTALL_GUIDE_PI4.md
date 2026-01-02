# 🚀 Installation Guide for Raspberry Pi 4

## Complete Setup Instructions for Your Robot Car

---

## 📋 Prerequisites

### Hardware Required:
- ✅ Raspberry Pi 4 (2GB RAM minimum, 4GB+ recommended)
- ✅ CSI Camera Module (Pi Camera Rev 1.3 with OV5647 sensor)
- ✅ MicroSD Card (32GB+ recommended, Class 10)
- ✅ Power Supply (5V 3A USB-C)
- ✅ Robot car chassis (with motors and wheels)
- ✅ Optional: Cooling fan or heatsink

### Software Required:
- ✅ Raspberry Pi OS Lite (Debian Trixie) - No desktop environment
- ✅ SSH access required (no GUI available)

---

## 🔧 Step 1: Set Up Raspberry Pi OS

### Option A: Fresh Install

1. **Download Raspberry Pi Imager**
   - Download from: https://www.raspberrypi.com/software/
   - Install on your PC/Mac

2. **Flash SD Card**
   ```
   1. Insert SD card into your computer
   2. Open Raspberry Pi Imager
   3. Choose OS: "Raspberry Pi OS (other)" → "Raspberry Pi OS Lite (64-bit)"
   4. Choose Storage: Your SD card
   5. Click Settings (gear icon) - IMPORTANT for headless setup:
      - Set hostname: robotcar
      - Enable SSH (REQUIRED - no desktop available)
      - Set username/password
      - Configure WiFi (REQUIRED for remote access)
   6. Click "Write"
   ```

3. **First Boot**
   ```bash
   # Insert SD card into Pi 4
   # Connect camera module to CSI port
   # Power on
   # Wait 2-3 minutes for first boot
   ```

### Option B: Update Existing System

```bash
sudo apt update
sudo apt upgrade -y
sudo reboot
```

---

## 📷 Step 2: Install Camera Tools and Test Camera

### Install Camera Tools

**IMPORTANT:** On newer Raspberry Pi OS (Trixie), the camera is enabled by default.
The camera enable/disable option has been removed from raspi-config.

```bash
# Install required camera utilities
sudo apt install -y rpicam-apps

# Note: The old 'libcamera-hello' command has been replaced with 'rpicam-hello'
# No need to enable camera in raspi-config - it's automatic
```

### Test Camera Detection

```bash
# Check if camera is detected
rpicam-hello --list-cameras

# Expected output for Pi Camera Rev 1.3:
# You should see: "ov5647" (5MP sensor)
# Example: "0 : ov5647 [2592x1944] (/base/soc/i2c0mux/i2c@1/ov5647@36)"
```

### Test Camera Capture

```bash
# Take a test photo (saved to current directory)
rpicam-still -o test.jpg

# Verify file was created
ls -lh test.jpg

# Optional: View on PC by copying via SCP
# On your PC: scp pi@[Pi-IP]:~/test.jpg .
```

---

## 🐍 Step 3: Install Python Dependencies

### Install System Packages

```bash
# Update package list
sudo apt update

# Install Python and pip
sudo apt install -y python3-pip python3-venv

# Install camera libraries
sudo apt install -y python3-picamera2 python3-libcamera

# Install OpenCV and dependencies
sudo apt install -y python3-opencv

# Install other required packages
sudo apt install -y \
    python3-numpy \
    python3-matplotlib \
    python3-scipy \
    libatlas-base-dev \
    libhdf5-dev

# Note: libqt4-test and libjasper-dev not needed for headless operation
```

### Install Jupyter Notebook

```bash
# Install Jupyter
pip3 install jupyter notebook

# Install ipywidgets for camera display
pip3 install ipywidgets
sudo jupyter nbextension enable --py widgetsnbextension
```

### Install AI/ML Libraries

```bash
# Install MediaPipe (for AI features)
pip3 install mediapipe

# Install other ML libraries
pip3 install scikit-learn
pip3 install imutils

# For face recognition (optional)
sudo apt install -y cmake
pip3 install dlib
pip3 install face-recognition
```

---

## 📦 Step 4: Transfer Your Code to Pi 4

### Method A: Using Git (Recommended)

```bash
# Install git if not already installed
sudo apt install -y git

# Navigate to your projects folder
cd ~
mkdir -p Projects
cd Projects

# Clone or copy your project
# If you have it on GitHub:
# git clone https://github.com/yourusername/makerobo_code.git

# If copying from PC, use SCP or file transfer
```

### Method B: Using SCP from Windows

```powershell
# On your Windows PC (in PowerShell)
# Replace with your Pi's IP address
scp -r "C:\Projects\AI\makerobo_code" pi@192.168.1.xxx:~/Projects/
```

### Method C: Using USB Drive

```bash
# Insert USB drive into Pi
# Find the drive
lsblk

# Mount it (replace sdX1 with your drive)
sudo mount /dev/sdX1 /mnt

# Copy files
cp -r /mnt/makerobo_code ~/Projects/

# Unmount
sudo umount /mnt
```

---

## 🚀 Step 5: Run the Test Script

```bash
# Navigate to project directory
cd ~/Projects/makerobo_code

# Run camera test script
python3 test_pi4_camera.py
```

**Expected Output:**
```
✅ ALL TESTS PASSED!
Your Raspberry Pi 4 camera is working correctly!
```

If tests fail, see troubleshooting section below.

---

## 📓 Step 6: Start Jupyter Notebook

### Start Jupyter Server

```bash
# Navigate to project directory
cd ~/Projects/makerobo_code

# Start Jupyter Notebook
jupyter notebook --ip=0.0.0.0 --no-browser
```

**You'll see output like:**
```
[I 12:34:56.789 NotebookApp] The Jupyter Notebook is running at:
[I 12:34:56.789 NotebookApp] http://192.168.1.xxx:8888/?token=abc123...
```

### Access Jupyter

**IMPORTANT: Since you're using Raspberry Pi OS Lite (no desktop):**
- You MUST access Jupyter from another computer on the same network
- The Pi has no desktop/browser, so all access is remote

**From your PC/laptop:**
1. Open web browser
2. Go to: `http://[Pi's IP address]:8888`
3. Copy the token from the SSH terminal and paste it
4. Example: `http://192.168.1.100:8888/?token=abc123...`

**To find your Pi's IP address:**
```bash
# On the Pi:
hostname -I
# Or:
ip addr show wlan0 | grep inet
```

---

## 🎯 Step 7: Run Your First Notebook

### Recommended First Notebook

1. **Navigate to:** `AI Code` folder
2. **Open:** `2.在OpenCV中调用CSI摄像头.ipynb`
3. **Click:** `Cell` → `Run All`
4. **You should see:** Live camera feed!

### Try These Next:

```
1. AI Code/4.OpenCV读取摄像头并显示帧率.ipynb
   → Camera with frame rate display

2. AI Code/11.OpenCV 动态线程测试摄训练工作.ipynb
   → Face detection

3. AI Code/18.使用MediaPipe 目标检测.ipynb
   → Object detection with AI
```

---

## 🔧 Troubleshooting

### Camera Not Detected

```bash
# Check camera status
vcgencmd get_camera
# Should show: supported=1 detected=1

# Check camera with rpicam tools (should show "ov5647" for Rev 1.3)
rpicam-hello --list-cameras

# If not detected:
# 1. Install camera tools if missing:
sudo apt install -y rpicam-apps
# 2. Power off Pi: sudo shutdown -h now
# 3. Check camera cable connection:
#    - Blue side faces AWAY from the board (towards camera)
#    - Cable inserted fully into CSI port near HDMI
# 4. Update firmware (Rev 1.3 may need updates):
sudo apt update && sudo apt full-upgrade -y
# 5. Power on and test again

# Note: Camera enable/disable has been removed from raspi-config
# On newer OS, camera is enabled by default

# For Rev 1.3 specific issues:
# Check kernel detection:
dmesg | grep ov5647
# Should see: "ov5647 10-0036: Model ID 0x5647"
```

### "No module named 'picamera2'" Error

```bash
# Install Picamera2
sudo apt install -y python3-picamera2

# If still issues, update system
sudo apt update
sudo apt full-upgrade -y
sudo reboot
```

### "No module named 'cv2'" Error

```bash
# Install OpenCV
sudo apt install -y python3-opencv

# Verify installation
python3 -c "import cv2; print(cv2.__version__)"
```

### "No module named 'mediapipe'" Error

```bash
# Install MediaPipe
pip3 install mediapipe

# For Pi 4, may need to install from wheel
# Check: https://github.com/google/mediapipe/releases
```

### Jupyter Not Starting

```bash
# Install/reinstall Jupyter
pip3 install --upgrade jupyter notebook

# Try starting with specific port
jupyter notebook --port=8888 --ip=0.0.0.0 --no-browser
```

### Low Performance / Slow FPS

**Note: Pi Camera Rev 1.3 (OV5647) is a 5MP sensor, older than v2/v3:**
- Maximum resolution: 2592x1944 (5MP)
- Best for 640x480 or 1280x720 in notebooks
- Slightly lower performance than newer cameras

```python
# In your notebooks, reduce resolution:
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (320, 240)}  # Smaller size
)

# Recommended for Pi Camera Rev 1.3:
# - 640x480 for AI/CV tasks
# - 1280x720 for basic capture
# - Avoid 1920x1080 for real-time processing

# Close unnecessary programs (important on Lite OS)
# Ensure good cooling (fan/heatsink)
```

### "Permission denied" Errors

```bash
# Add user to video group
sudo usermod -a -G video $USER

# Reboot
sudo reboot
```

---

## ⚡ Performance Optimization Tips

### 1. Increase GPU Memory

```bash
sudo raspi-config
# Performance Options > GPU Memory > Set to 256MB
sudo reboot
```

### 2. Overclock (Optional, Use with Cooling)

```bash
sudo nano /boot/config.txt

# Add these lines:
over_voltage=2
arm_freq=1750

# Save and reboot
sudo reboot
```

### 3. Desktop Environment

**You're already running Raspberry Pi OS Lite - no desktop to disable!**
```bash
# OS Lite has no desktop by default - maximum performance already
# All operations are CLI-only via SSH
# This is optimal for robot car applications
```

### 4. Monitor Temperature

```bash
# Check temperature
vcgencmd measure_temp

# Keep below 70°C for best performance
# Use cooling if needed
```

---

## 📷 Pi Camera Rev 1.3 Specific Notes

### Camera Specifications
```
Model: Raspberry Pi Camera Module Rev 1.3
Sensor: OmniVision OV5647
Resolution: 5 Megapixels (2592 × 1944 pixels)
Video: 1080p30, 720p60, 640x480p60/90
Still Image: 2592 x 1944
Sensor Size: 1/4"
Pixel Size: 1.4 μm × 1.4 μm
Focus: Fixed focus
Release: 2013
```

### Recommended Settings for Rev 1.3
```python
# Optimal configuration for Pi Camera Rev 1.3 in notebooks:
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}  # Best for real-time
)

# For better quality (slower processing):
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (1280, 720)}
)

# For still capture:
config = picamera.create_still_configuration(
    main={"format": 'RGB888', "size": (2592, 1944)}  # Full resolution
)
```

### Known Limitations
- Older sensor, slightly noisier in low light than v2/v3
- Fixed focus (no autofocus)
- Lower frame rate at high resolutions
- Works perfectly for robot car applications!

---

## 🤖 Robot Car Specific Setup

### Install Robot Control Libraries

```bash
# Install GPIO libraries
sudo apt install -y python3-gpiozero python3-pigpio

# Install I2C tools (for motor controllers)
sudo apt install -y i2c-tools python3-smbus

# Enable I2C interface
sudo raspi-config
# Interface Options > I2C > Enable
```

### Test Your Robot Libraries

```python
# In Python or Jupyter:
import sys
sys.path.append('/home/pi/Projects/makerobo_code')
from LOBOROBOT import *

# Test motor control (be careful!)
# Make sure robot is elevated or wheels can spin freely
```

---

## 📚 Quick Reference Commands

### Start Jupyter Notebook
```bash
cd ~/Projects/makerobo_code
jupyter notebook --ip=0.0.0.0 --no-browser
```

### Test Camera
```bash
# Quick camera check
rpicam-hello --list-cameras

# Full Python test
python3 ~/Projects/makerobo_code/test_pi4_camera.py
```

### Check System Info
```bash
# Pi model
cat /proc/device-tree/model

# OS version
cat /etc/os-release

# Temperature
vcgencmd measure_temp

# Camera status
vcgencmd get_camera

# List cameras
rpicam-hello --list-cameras
```

### Update System
```bash
sudo apt update
sudo apt upgrade -y
sudo reboot
```

---

## 🎓 Learning Path

### Week 1: Camera Basics
- [ ] Run camera test script
- [ ] Complete notebook 2 (Camera basics)
- [ ] Complete notebook 4 (Camera with FPS)

### Week 2: Computer Vision
- [ ] Face detection (notebooks 11-13)
- [ ] Object tracking (notebooks 6-9)
- [ ] QR code detection (notebook 10)

### Week 3: AI Features
- [ ] MediaPipe object detection (18)
- [ ] Hand tracking (20)
- [ ] Gesture recognition (21)

### Week 4: Robot Car
- [ ] Integrate camera with robot movement
- [ ] Autonomous navigation
- [ ] Custom applications

---

## 📞 Additional Resources

### Official Documentation
- Raspberry Pi: https://www.raspberrypi.com/documentation/
- Picamera2: https://datasheets.raspberrypi.com/camera/picamera2-manual.pdf
- OpenCV: https://docs.opencv.org/

### Community Forums
- Raspberry Pi Forums: https://forums.raspberrypi.com/
- Stack Overflow: Search "raspberry pi 4 camera"

### Your Project Files
- [README.md](README.md) - Project overview
- [QUICK_START_PI4.md](QUICK_START_PI4.md) - Quick testing
- [PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md) - Technical details

---

## ✅ Installation Checklist

```
Hardware Setup:
[ ] Pi 4 powered with adequate supply (5V 3A)
[ ] Camera module connected to CSI port
[ ] SD card with Raspberry Pi OS installed
[ ] Network connection (WiFi or Ethernet)
[ ] Adequate cooling (heatsink/fan recommended)

Software Setup:
[ ] System updated (apt update && upgrade)
[ ] Camera enabled in raspi-config
[ ] Camera tested with libcamera-still
[ ] Python 3 and pip installed
[ ] Picamera2 library installed
[ ] OpenCV installed
[ ] Jupyter Notebook installed
[ ] Project files copied to Pi

Testing:
[ ] Camera test script passes
[ ] Jupyter starts successfully
[ ] Can access Jupyter from browser
[ ] First notebook runs without errors
[ ] Camera feed displays correctly

Ready to Build! 🎉
```

---

## 🎊 You're Ready!

Your Raspberry Pi 4 is now fully configured and ready to run your robot car code!

**Next Steps:**
1. Open Jupyter Notebook
2. Start with basic camera notebooks
3. Progress to AI features
4. Build your autonomous robot car!

**Happy Making! 🤖📷🚗**

---

*Last Updated: January 1, 2026*
*For Raspberry Pi 4 with Picamera2*
