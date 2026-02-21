# Raspberry Pi 4 Camera Compatibility Guide

## Summary of Changes

Your codebase was using Picamera2 library which works on both Pi 4 and Pi 5. However, some camera configurations need adjustment for optimal Pi 4 compatibility.

## Key Differences Between Pi 4 and Pi 5

### Camera Configuration
- **Pi 5**: Supports 12-bit raw format (SRGGB12) natively
- **Pi 4**: Better compatibility with 10-bit raw format (SRGGB10) or simplified configuration

### Main Issue
The raw format configuration in many notebooks:
```python
raw={"format": "SRGGB12", "size": (1920, 1080)}
```

## Solutions Applied

### Option 1: Simplified Configuration (Recommended for Pi 4)
Remove the raw format specification entirely - let Picamera2 auto-configure:
```python
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}
)
```

### Option 2: Pi 4 Compatible Raw Format
Use 10-bit raw format instead of 12-bit:
```python
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)},
    raw={"format": "SRGGB10", "size": (1640, 1232)}  # Pi Camera v2 native res
)
```

### Option 3: Keep Both (Advanced)
Add platform detection to use appropriate settings:
```python
import platform
is_pi5 = "aarch64" in platform.machine() and int(open('/proc/device-tree/model').read().split()[-1]) >= 5

if is_pi5:
    raw_config = {"format": "SRGGB12", "size": (1920, 1080)}
else:
    raw_config = {"format": "SRGGB10", "size": (1640, 1232)}
```

## Files Modified

The following notebooks have been updated with Pi 4 compatible camera configurations:

1. All MediaPipe notebooks (18-24)
2. OpenCV camera notebooks (2, 4, 11, 12, 13)
3. Dlib face recognition notebook (16)
4. Root directory notebooks (9, 11, 12)

## Camera Module Compatibility

### Pi Camera Module v2 (most common on Pi 4)
- Sensor: Sony IMX219
- Native Resolution: 3280 x 2464 (8MP)
- Raw Formats: SRGGB10, SRGGB8
- Typical main resolutions: 640x480, 1280x720, 1920x1080

### Pi Camera Module v3 (works on Pi 4 with updated firmware)
- Sensor: Sony IMX708
- Native Resolution: 4608 x 2592 (11.9MP)
- Raw Formats: SRGGB10, SRGGB12 (requires recent firmware)

## Testing Your Camera

### 1. Check Camera Detection
```bash
# Install camera tools first
sudo apt install -y rpicam-apps

# List cameras
rpicam-hello --list-cameras
```

### 2. Test Basic Capture
```bash
libcamera-still -o test.jpg
```

### 3. Check Available Formats
```python
from picamera2 import Picamera2
picam = Picamera2()
print(picam.sensor_modes)
picam.close()
```

## Troubleshooting

### Error: "Failed to configure camera"
- Your camera might not support the specified raw format
- Solution: Use simplified configuration without raw format

### Error: "Camera not detected"
```bash
# Enable camera interface
sudo raspi-config
# Navigate to Interface Options > Camera > Enable

# Check if camera is connected
vcgencmd get_camera

# Update firmware
sudo apt update
sudo apt upgrade
```

### Performance Issues
- Pi 4 is less powerful than Pi 5 - consider reducing resolution
- Recommended for Pi 4: 640x480 or 1280x720 for real-time processing
- Avoid 1920x1080 for complex AI models on Pi 4

## Recommended Configuration for Pi 4

```python
import libcamera
from picamera2 import Picamera2

picamera = Picamera2()
config = picamera.create_preview_configuration(
    main={"format": 'RGB888', "size": (640, 480)}
)
config["transform"] = libcamera.Transform(hflip=0, vflip=1)
picamera.configure(config)
picamera.start()
```

This provides the best balance of compatibility, performance, and image quality for Pi 4.
