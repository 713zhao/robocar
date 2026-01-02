# 🚀 Quick Commands Cheat Sheet - Raspberry Pi 4 Robot Car

## Essential Commands

### 📷 Camera Commands
```bash
# Install camera tools (required on newer OS)
sudo apt install -y rpicam-apps

# List available cameras
rpicam-hello --list-cameras

# Take a photo
rpicam-still -o test.jpg

# Check camera status
vcgencmd get_camera
# Should show: supported=1 detected=1

# Note: Camera enable/disable removed from raspi-config
# Camera is enabled by default on newer Raspberry Pi OS
```

### 🔧 System Setup
```bash
# Install camera tools
sudo apt install -y rpicam-apps

# Enable I2C (for motors)
sudo raspi-config nonint do_i2c 0

# Update system
sudo apt update && sudo apt upgrade -y

# Reboot
sudo reboot
```

### 🐍 Installation Commands
```bash
# Quick install all dependencies (run once)
chmod +x setup_pi4.sh
./setup_pi4.sh

# OR install manually:
sudo apt install -y python3-picamera2 python3-opencv python3-numpy
pip3 install jupyter mediapipe ipywidgets
```

### 📓 Jupyter Notebook
```bash
# Start Jupyter (from project directory)
cd ~/Projects/makerobo_code
jupyter notebook --ip=0.0.0.0 --no-browser

# Access from browser:
# http://[Pi's IP]:8888
# Token shown in terminal output
```

### 🧪 Testing
```bash
# Test camera with Python script
python3 test_pi4_camera.py

# Test camera with rpicam tools
rpicam-hello -t 5000

# Check Python libraries
python3 -c "import cv2; print('OpenCV:', cv2.__version__)"
python3 -c "from picamera2 import Picamera2; print('Picamera2: OK')"
python3 -c "import mediapipe; print('MediaPipe: OK')"
```

### 📊 System Monitoring
```bash
# Check temperature
vcgencmd measure_temp

# Check memory
free -h

# Check disk space
df -h

# Monitor processes
htop  # (install: sudo apt install htop)

# Check CPU frequency
vcgencmd measure_clock arm
```

### 🔌 GPIO & Hardware
```bash
# List I2C devices
i2cdetect -y 1

# Check GPIO usage
pinout

# Test GPIO pin
raspi-gpio get
```

### 🌐 Network
```bash
# Find Pi's IP address
hostname -I

# Check WiFi status
iwconfig

# Connect to WiFi
sudo raspi-config
# System Options > Wireless LAN
```

### 📂 File Transfer

#### From Windows PC to Pi:
```powershell
# Using SCP (in PowerShell)
scp -r "C:\Projects\AI\makerobo_code" pi@[Pi-IP]:~/Projects/
```

#### From Pi to Windows PC:
```bash
# On Pi
scp -r ~/Projects/makerobo_code user@[PC-IP]:/path/to/destination
```

#### Using SFTP:
```bash
# On PC, use FileZilla or WinSCP
# Connect to Pi's IP with SSH credentials
```

### 🛠️ Troubleshooting Commands

#### Camera Issues:
```bash
# Install camera tools
sudo apt install -y rpicam-apps

# Check camera module
ls /dev/video*

# Camera kernel messages
dmesg | grep -i camera

# Update system (important for camera support)
sudo apt update && sudo apt full-upgrade -y
sudo reboot

# Note: Camera enable option removed from raspi-config on newer OS
```

#### Python Issues:
```bash
# Reinstall Picamera2
sudo apt remove python3-picamera2
sudo apt install python3-picamera2

# Check Python path
which python3
python3 --version
```

#### Performance Issues:
```bash
# Check what's running
top

# Check temperature (throttling starts at 80°C)
vcgencmd measure_temp

# Check for throttling
vcgencmd get_throttled
# 0x0 = OK, anything else = throttled
```

#### Service Management:
```bash
# Stop unnecessary services
sudo systemctl stop bluetooth
sudo systemctl disable bluetooth

# Free up memory
sudo sync
echo 3 | sudo tee /proc/sys/vm/drop_caches
```

### 🎯 Quick Project Commands

#### Start Working:
```bash
# Full workflow
cd ~/Projects/makerobo_code
python3 test_pi4_camera.py  # Test camera
jupyter notebook --ip=0.0.0.0 --no-browser  # Start Jupyter
```

#### Stop Working:
```bash
# In Jupyter: File > Quit
# Or Ctrl+C in terminal running Jupyter
```

#### Update Project:
```bash
cd ~/Projects/makerobo_code
git pull  # If using git
python3 update_pi4_camera_config.py  # Re-run if needed
```

### 📋 Configuration Files

#### Edit boot config:
```bash
sudo nano /boot/config.txt

# Useful settings:
# gpu_mem=256  # Increase GPU memory
# dtoverlay=vc4-kms-v3d,cma-256  # Camera driver
# arm_freq=1750  # Overclock (use with cooling)
```

#### Edit Python config:
```bash
# Create virtual environment (optional)
python3 -m venv ~/robotcar_env
source ~/robotcar_env/bin/activate
```

### 🔍 Useful One-Liners

```bash
# Show all USB devices
lsusb

# Show all cameras
v4l2-ctl --list-devices

# Show Pi model
cat /proc/device-tree/model

# Show OS version
cat /etc/os-release

# Show all installed Python packages
pip3 list

# Find Jupyter notebooks
find ~ -name "*.ipynb"

# Check disk usage by folder
du -sh ~/Projects/*

# Watch temperature in real-time
watch -n 1 vcgencmd measure_temp
```

### 🚨 Emergency Commands

```bash
# System is frozen - force reboot (from SSH)
sudo reboot -f

# Safe shutdown
sudo shutdown -h now

# Fix broken packages
sudo apt --fix-broken install

# Reconfigure all packages
sudo dpkg-reconfigure -a
```

### 📝 Create Aliases (Optional)

Add to `~/.bashrc`:
```bash
nano ~/.bashrc

# Add these lines:
alias camera-test='rpicam-hello --list-cameras'
alias jupyter-start='cd ~/Projects/makerobo_code && jupyter notebook --ip=0.0.0.0 --no-browser'
alias temp='vcgencmd measure_temp'
alias update='sudo apt update && sudo apt upgrade -y'

# Save and reload:
source ~/.bashrc
```

### 🎓 Learning Commands

```bash
# Python help
python3 -c "import cv2; help(cv2.VideoCapture)"

# List available notebook kernels
jupyter kernelspec list

# Start Python interactive
python3

# Check OpenCV build info
python3 -c "import cv2; print(cv2.getBuildInformation())"
```

---

## 📱 Remote Access

### SSH:
```bash
# From PC/Mac/Linux:
ssh pi@[Pi-IP]

# With X forwarding (for GUI apps):
ssh -X pi@[Pi-IP]
```

### VNC (Optional):
```bash
# Enable VNC
sudo raspi-config
# Interface Options > VNC > Enable

# Then use VNC Viewer on your PC
```

---

## 🔗 Quick Links

- Full Guide: [INSTALL_GUIDE_PI4.md](INSTALL_GUIDE_PI4.md)
- Troubleshooting: [PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md)
- Quick Start: [QUICK_START_PI4.md](QUICK_START_PI4.md)
- Project Info: [README.md](README.md)

---

**💡 Pro Tip:** Bookmark this file on your Pi's desktop for quick reference!

```bash
# Create desktop shortcut
echo "[Desktop Entry]
Name=Robot Car Commands
Type=Link
URL=file://$HOME/Projects/makerobo_code/COMMANDS_CHEATSHEET.md
Icon=utilities-terminal" > ~/Desktop/RobotCommands.desktop
chmod +x ~/Desktop/RobotCommands.desktop
```
