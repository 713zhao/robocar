# Raspberry Pi 4 - Quick Start Testing Guide

## What Was Changed?

✓ **41 notebook files** have been updated for Raspberry Pi 4 compatibility!

### Main Change:
All Picamera2 configurations that previously used:
```python
raw={"format": "SRGGB12", "size": (1920, 1080)}
```

Have been simplified to work optimally on Pi 4:
```python
# Pi 4 compatible - auto-configuration
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}
)
```

## Quick Test on Your Raspberry Pi 4

### Step 1: Check Camera Connection
```bash
# Open terminal on your Pi 4 and run:
# First install camera tools
sudo apt install -y rpicam-apps

# Then list cameras
rpicam-hello --list-cameras
```

Expected output: You should see your camera detected (e.g., "ov5647" for Camera Rev 1.3)

### Step 2: Test Camera Capture
```bash
rpicam-still -o test.jpg
```

Expected result: A test.jpg image should be created

### Step 3: Test a Notebook
1. Open any of the updated camera notebooks (e.g., [AI Code/2.在OpenCV 中调用CSI摄像头.ipynb](AI%20Code/2.在OpenCV%20中调用CSI摄像头.ipynb))
2. Run all cells
3. You should see live camera feed

### Common Test Notebooks:
- [AI Code/2.在OpenCV 中调用CSI摄像头.ipynb](AI%20Code/2.在OpenCV%20中调用CSI摄像头.ipynb) - Basic camera test
- [AI Code/4.OpenCV读取摄像头并显示帧率.ipynb](AI%20Code/4.OpenCV读取摄像头并显示帧率.ipynb) - Camera with FPS display
- [AI Code/18.使用MediaPipe 目标检测.ipynb](AI%20Code/18.使用MediaPipe%20目标检测.ipynb) - Object detection

## Troubleshooting

### Camera Not Detected?
```bash
# Enable camera interface
sudo raspi-config
# Navigate to: Interface Options > Camera > Enable
# Reboot: sudo reboot
```

### "Failed to configure camera" Error?
Your camera may need a firmware update:
```bash
sudo apt update
sudo apt upgrade
sudo reboot
```

### Performance Issues on Pi 4?
The code defaults to 640x480 resolution which is optimal for Pi 4. If you need higher resolution:
- 1280x720 works well for most applications
- Avoid 1920x1080 for real-time AI/CV tasks on Pi 4

### Need Different Format?
Edit the configuration in your notebook:
```python
# Change resolution:
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (1280, 720)}  # Change here
)
```

## Updated Files List

### Main Camera Notebooks (Root):
- 9.基础测试库摄训练.ipynb
- 10.基础测试编码识别技巧准备教程.ipynb
- 11.OpenCV摄像头调试线程操作训练.ipynb
- 12.OpenCV 摄像头调试测试人脸操作训练.ipynb
- 8.基础测试数据交换.ipynb

### AI Code Notebooks:
- 2.在OpenCV中调用CSI摄像头.ipynb
- 4.OpenCV读取摄像头并显示帧率.ipynb
- 6.OpenCV绘制与填充检测.ipynb
- 7.OpenCV 人脸和眼睛检测.ipynb
- 11-24. All MediaPipe and advanced CV notebooks

## Performance Recommendations for Pi 4

| Task | Recommended Resolution | Notes |
|------|----------------------|-------|
| Basic camera preview | 640x480 | Best FPS |
| Face detection | 640x480 or 1280x720 | Good balance |
| Object detection | 640x480 | Acceptable speed |
| Hand tracking | 640x480 | Real-time |
| Pose estimation | 640x480 | May be slow on complex scenes |
| High-quality capture | 1920x1080 | For photos, not real-time |

## Next Steps

1. ✅ Camera working? Start with basic tutorials
2. ✅ Try face detection notebooks (AI Code/12.ipynb)
3. ✅ Explore MediaPipe examples (AI Code/18-24.ipynb)
4. ✅ Build your robot car applications!

## Need More Help?

See the detailed guide: [PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md)

---

**Happy Making! 🤖📷**
