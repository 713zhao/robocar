# 🤖 Raspberry Pi 4 Robot Car Project

## 🎯 Project Overview

A comprehensive **Object-Oriented Python system** for controlling a Raspberry Pi 4 robot car with multiple sensors, autonomous navigation, and AI-powered computer vision capabilities.

✅ **Fully updated for Raspberry Pi 4 compatibility**  
✅ **41 AI notebooks** for learning and experimentation  
✅ **Production-ready OOP robot control system**  
✅ **Autonomous obstacle avoidance algorithms**  

---

## 📦 What Was Changed?

✅ **41 Jupyter notebooks** updated  
✅ **Camera configurations** optimized for Pi 4  
✅ **Removed** Pi 5-specific raw format settings  
✅ **Added** compatibility documentation  

---

## 📚 Documentation & Resources

### 🤖 **Robot Car Implementation**
- **[doc/README_OOP.md](doc/README_OOP.md)** - Complete OOP architecture & components
- **[doc/ROBOT_COMPONENTS_SUMMARY.md](doc/ROBOT_COMPONENTS_SUMMARY.md)** - Hardware & component details

### 🚀 **Installation & Setup**
- **[doc/INSTALL_GUIDE_PI4.md](doc/INSTALL_GUIDE_PI4.md)** - Complete installation guide for Pi 4
- **[doc/QUICK_START_PI4.md](doc/QUICK_START_PI4.md)** - Quick start testing guide
- **[doc/SETUP_QUICK_LITE_REV13.md](doc/SETUP_QUICK_LITE_REV13.md)** - Setup for Pi OS Lite + Camera Rev 1.3
- **[doc/SETUP_WORKFLOW.md](doc/SETUP_WORKFLOW.md)** - Complete setup workflow with diagrams

### 🔧 **Technical Documentation**
- **[doc/PI4_COMPATIBILITY_GUIDE.md](doc/PI4_COMPATIBILITY_GUIDE.md)** - Camera & library compatibility
- **[doc/UPDATE_NOTICE_JAN2026.md](doc/UPDATE_NOTICE_JAN2026.md)** - Important January 2026 updates
- **[doc/OBSTACLE_AVOIDANCE_ALGORITHM.md](doc/OBSTACLE_AVOIDANCE_ALGORITHM.md)** - Autonomous navigation
- **[doc/DEPLOYMENT_TESTING_GUIDE.md](doc/DEPLOYMENT_TESTING_GUIDE.md)** - Testing procedures

### 📖 **Reference & Quick Start**
- **[doc/COMMANDS_CHEATSHEET.md](doc/COMMANDS_CHEATSHEET.md)** - Quick command reference
- **[doc/QUICK_REFERENCE.py](doc/QUICK_REFERENCE.py)** - Code snippets for common tasks

---

## 🤖 Robot Car System

### Main Components

**Core Application Files:**
```
robot_main.py          # Main robot control program
robot_car.py           # Simple robot implementation
robot_car_oop.py       # Full OOP robot system with interactive menu
camera_stream_server.py # Camera streaming over HTTP
LOBOROBOT.py          # Hardware control library (vendor library)
update_pi4_camera_config.py # Configuration updater utility
```

**Component Libraries:**
```
components/
├── motor_controller.py       # DC motor control with PWM
├── ultrasonic_sensor.py      # HC-SR04 distance sensor
├── buzzer.py                 # Audio feedback
├── camera.py                 # Pi Camera + OpenCV
├── camera_servo.py           # Camera pan/tilt servo
├── lcd_display.py            # I2C LCD1602 display
└── dht11_sensor.py           # Temperature/humidity sensor
```

### Key Features
✅ **Autonomous obstacle avoidance** - Real-time sensor navigation  
✅ **Multi-threaded camera streaming** - HTTP video feed  
✅ **AI computer vision** - Face/object detection with OpenCV & MediaPipe  
✅ **Complete OOP architecture** - Professional modular design  
✅ **41 AI training notebooks** - Learn and experiment  

---

## 🚀 Quick Start on Your Raspberry Pi 4

### ⚡ Super Quick Setup (5 minutes):
```bash
# 1. Copy project to your Pi
# 2. Run automated setup script
chmod +x services/setup_pi4.sh
./services/setup_pi4.sh

# 3. Reboot
sudo reboot

# 4. Test camera
python3 test/test_pi4_camera.py

# 5. Start Jupyter
cd ~/Projects/makerobo_code
jupyter notebook --ip=0.0.0.0 --no-browser
```

### 📖 Detailed Installation:
See **[doc/INSTALL_GUIDE_PI4.md](doc/INSTALL_GUIDE_PI4.md)** for complete step-by-step instructions including:
- Raspberry Pi OS installation
- Camera setup and testing
- All Python dependencies
- Jupyter configuration
- Troubleshooting common issues

### 📋 Manual Steps:
If you prefer manual installation, see the detailed guide. Key commands:

### Step 1: Check Camera
```bash
# Install camera tools
sudo apt install -y rpicam-apps

# Test camera
rpicam-hello --list-cameras
```

### Step 2: Test Basic Capture
```bash
rpicam-still -o test.jpg
```

### Step 3: Run a Notebook
Try one of these:
- `AI Code/2.在OpenCV中调用CSI摄像头.ipynb` - Basic camera test
- `AI Code/18.使用MediaPipe 目标检测.ipynb` - Object detection

---

## 📊 What Changed in the Code?

### Before (Pi 5 format):
```python
picamera = Picamera2()
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)},
    raw={"format": "SRGGB12", "size": (1920, 1080)}  # ❌ Pi 5 specific
)
config["transform"] = libcamera.Transform(hflip=0, vflip=1)
picamera.configure(config)
```

### After (Pi 4 compatible):
```python
picamera = Picamera2()
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}  # ✅ Works on Pi 4
)
config["transform"] = libcamera.Transform(hflip=0, vflip=1)
picamera.configure(config)
```

---

## 📁 Updated Notebooks Categories

### OpenCV Basics
- Camera initialization and preview
- Video display with frame rate
- Drawing and detection

### Computer Vision
- Face detection (Haar Cascade)
- Face and eye detection
- Object tracking
- QR code detection

### MediaPipe AI
- Object detection (18)
- Image classification (19)
- Hand landmark detection (20)
- Gesture recognition (21)
- Face detection (22)
- Face landmarks (23)
- Pose estimation (24)

### Advanced
- Dlib face recognition (16)
- SSD MobileNet detection (15)
- OpenCV DNN detection (14)

---

## ⚙️ Performance Tips for Pi 4

| Resolution | Use Case | Expected FPS |
|-----------|----------|--------------|
| 640x480 | Most AI tasks | 15-30 FPS |
| 1280x720 | Face detection | 10-20 FPS |
| 1920x1080 | Still capture only | N/A |

**Recommendation:** Stick with **640x480** for real-time AI applications on Pi 4.

---

## 🔧 Troubleshooting

### Camera Not Working?

1. **Enable camera interface:**
   ```bash
   sudo raspi-config
   # Interface Options > Camera > Enable
   sudo reboot
   ```

2. **Update system:**
   ```bash
   sudo apt update
   sudo apt upgrade
   sudo reboot
   ```

3. **Check camera:**
   ```bash
   vcgencmd get_camera
   # Should show: supported=1 detected=1
   ```

### Still Having Issues?

See detailed guides:
- [doc/QUICK_START_PI4.md](doc/QUICK_START_PI4.md) for quick fixes
- [doc/PI4_COMPATIBILITY_GUIDE.md](doc/PI4_COMPATIBILITY_GUIDE.md) for in-depth help

---

## ✅ Testing Checklist

Before starting your robot, verify:

- [ ] Camera is detected: `rpicam-hello --list-cameras`
- [ ] Can capture image: `rpicam-still -o test.jpg`
- [ ] Ultrasonic sensor works: `python3 test/test_ultrasonic_sensor.py`
- [ ] Hardware connections: `python3 test/test_hardware_connections.py`
- [ ] Basic notebook runs: Try `training/03.Basic_Camera_Tutorial.ipynb`
- [ ] AI detection works: Try `AI Code/18.使用MediaPipe 目标检测.ipynb`
- [ ] Robot control: Test `python3 robot_car.py` or `python3 robot_car_oop.py`

---

## 🎓 Recommended Learning Path

### Phase 1: Robot Hardware Basics (Start here!)
1. **training/01.Basic_Servo_Test.ipynb** - Servo motor control
2. **training/02.Buzzer_Button_Test.ipynb** - Buzzer and button input
3. **training/03.Basic_Camera_Tutorial.ipynb** - Camera basics

### Phase 2: Sensor Integration
4. **training/04-05.Camera Detection** - Color & object detection basics
5. **test/test_hardware_connections.py** - Verify all hardware connections
6. **test/test_ultrasonic_sensor.py** - Distance sensor testing

### Phase 3: OpenCV Computer Vision
7. **AI Code/ - OpenCV basics** - Learn image processing
8. **training/07.Haar_Face_Recognition.ipynb** - Face detection
9. **training/11-12.Advanced Camera & Threading** - Multi-threaded video

### Phase 4: Modern AI (MediaPipe)
10. **AI Code/18.使用MediaPipe 目标检测.ipynb** - Object detection
11. **AI Code/20.使用MediaPipe 手部关键点检测.ipynb** - Hand detection
12. **AI Code/22.使用MediaPipe 人脸识别.ipynb** - Face detection
13. **AI Code/24.使用MediaPipe 姿态估计.ipynb** - Pose estimation

### Phase 5: Build Your Autonomous Robot! 🤖🚗
14. **python3 robot_car.py** - Simple robot control
15. **python3 robot_car_oop.py** - Full OOP robot system
16. **python3 robot_main.py** - Production robot with all features

**Tip:** Each phase builds on the previous one. Complete all checkpoints before moving forward!

---

## 📋 Project Structure

```
robocar/
├── README.md                          # 📖 This file
├── requirements.txt                   # 📦 Python dependencies
├── autonomous_config.json             # ⚙️ Robot configuration
│
├── 🤖 Robot Control System
├── robot_main.py                      # ⭐ Main robot program
├── robot_car.py                       # Simple implementation
├── robot_car_oop.py                   # Full OOP system
├── camera_stream_server.py            # Camera HTTP server
├── LOBOROBOT.py                       # Hardware library
│
├── components/                        # 🧩 Modular components
│   ├── motor_controller.py
│   ├── ultrasonic_sensor.py
│   ├── buzzer.py
│   ├── camera.py
│   ├── camera_servo.py
│   ├── lcd_display.py
│   └── dht11_sensor.py
│
├── 📁 doc/                            # 📚 Documentation
│   ├── README_OOP.md
│   ├── INSTALL_GUIDE_PI4.md
│   ├── QUICK_START_PI4.md
│   ├── PI4_COMPATIBILITY_GUIDE.md
│   ├── UPDATE_NOTICE_JAN2026.md
│   ├── OBSTACLE_AVOIDANCE_ALGORITHM.md
│   ├── ROBOT_COMPONENTS_SUMMARY.md
│   ├── SETUP_WORKFLOW.md
│   ├── DEPLOYMENT_TESTING_GUIDE.md
│   ├── COMMANDS_CHEATSHEET.md
│   └── QUICK_REFERENCE.py
│
├── 🎓 training/                       # 📓 Jupyter Notebooks (12 root notebooks)
│   ├── 01.Basic_Servo_Test.ipynb
│   ├── 02.Buzzer_Button_Test.ipynb
│   ├── 03-12.Camera & Detection notebooks
│   └── ... (UPDATED for Pi 4 ✅)
│
├── 📁 AI Code/                        # 🤖 AI Training (41 advanced notebooks)
│   ├── OpenCV tutorials
│   ├── MediaPipe AI notebooks
│   ├── Face/object detection
│   └── ... (UPDATED for Pi 4 ✅)
│
├── 🧪 test/                           # ✅ Test Scripts
│   ├── test_hardware_connections.py
│   ├── test_pi4_camera.py
│   ├── test_ultrasonic_sensor.py
│   ├── quick_test_ultrasonic.py
│   ├── check_ultrasonic_pins.py
│   └── diagnostic_ultrasonic.py
│
├── 🔧 services/                       # ⚙️ System Services
│   ├── robot/
│   │   ├── robot-car.service
│   │   └── install_robot_autostart.sh
│   ├── bluetooth/
│   │   ├── bluetooth-speaker.service
│   │   ├── connect_fedog_audio.sh
│   │   ├── connect_bluetooth_speaker.sh
│   │   ├── install_bluetooth_autostart.sh
│   │   ├── manage_dual_audio.sh
│   │   └── audio_manager.py
│   ├── setup_pi4.sh
│   └── setup_oop.sh
│
├── examples/                          # 📚 Example Programs
├── templates/                         # 🎨 Web UI templates
├── sounds/                            # 🔊 Audio files
├── tools/                             # 🛠️ Utility tools
└── image/                             # 📷 Images
```

---

## 🎉 Getting Started

Your codebase is now **fully compatible with Raspberry Pi 4** and organized for optimal workflow:

✅ **Training Notebooks** - 53 Jupyter notebooks for learning (12 basic + 41 advanced)  
✅ **Test Scripts** - 6 comprehensive testing utilities  
✅ **Production Code** - Full OOP robot control system ready to deploy  
✅ **Documentation** - 12 guides covering every aspect  
✅ **Services** - Systemd services for auto-startup and Bluetooth  

### Quick Start Options:

**Option A: Learn First (Recommended)**
```bash
cd ~/robocar
jupyter notebook --ip=0.0.0.0 --no-browser
# Then open training/01.Basic_Servo_Test.ipynb
```

**Option B: Test Hardware**
```bash
python3 test/test_hardware_connections.py
python3 test/test_pi4_camera.py
```

**Option C: Run Robot**
```bash
python3 robot_main.py              # Full-featured robot
python3 robot_car_oop.py           # Interactive menu
python3 robot_car.py               # Quick test
```

---

## 📖 More Information

- **Architecture & Design:** [doc/README_OOP.md](doc/README_OOP.md)
- **Installation Details:** [doc/INSTALL_GUIDE_PI4.md](doc/INSTALL_GUIDE_PI4.md)
- **Troubleshooting:** [doc/QUICK_START_PI4.md](doc/QUICK_START_PI4.md)
- **Hardware Components:** [doc/ROBOT_COMPONENTS_SUMMARY.md](doc/ROBOT_COMPONENTS_SUMMARY.md)
- **Autonomous Navigation:** [doc/OBSTACLE_AVOIDANCE_ALGORITHM.md](doc/OBSTACLE_AVOIDANCE_ALGORITHM.md)

**Happy coding and enjoy building your robot car! 🤖📷🚗**

---

*Last Updated: 2026-02-21*  
*Reorganized with OOP system, expanded documentation, and improved folder structure*
