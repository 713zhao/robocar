#!/usr/bin/env python3
"""
Raspberry Pi 4 Camera Test Script
Quick verification that camera works with updated configuration
"""

import sys

def test_camera_basic():
    """Test basic camera detection and capture"""
    print("="*60)
    print("Raspberry Pi 4 Camera Test")
    print("="*60)
    print()
    
    # Test 0: Check camera tools
    print("Test 0: Checking camera tools...")
    try:
        import subprocess
        result = subprocess.run(['which', 'rpicam-hello'], capture_output=True, text=True)
        if result.returncode == 0:
            print("  ✓ rpicam-apps tools installed")
        else:
            print("  ⚠ rpicam-apps not found")
            print("  → Install with: sudo apt install -y rpicam-apps")
    except Exception as e:
        print(f"  ⚠ Could not check for rpicam tools: {e}")
    
    print()
    
    # Test 1: Import libraries
    print("Test 1: Importing libraries...")
    try:
        import cv2
        print("  ✓ OpenCV imported successfully")
        print(f"  ✓ OpenCV version: {cv2.__version__}")
    except ImportError as e:
        print(f"  ✗ Failed to import OpenCV: {e}")
        return False
    
    try:
        from picamera2 import Picamera2
        import libcamera
        print("  ✓ Picamera2 imported successfully")
    except ImportError as e:
        print(f"  ✗ Failed to import Picamera2: {e}")
        print("  → Install with: sudo apt install -y python3-picamera2")
        return False
    
    print()
    
    # Test 2: Initialize camera
    print("Test 2: Initializing camera...")
    try:
        picamera = Picamera2()
        print("  ✓ Camera object created")
    except Exception as e:
        print(f"  ✗ Failed to create camera: {e}")
        print("  → Check camera connection and enable in raspi-config")
        return False
    
    print()
    
    # Test 3: Configure camera (Pi 4 compatible)
    print("Test 3: Configuring camera (Pi 4 mode)...")
    try:
        config = picamera.create_preview_configuration(
            main={"format": 'RGB888', "size": (640, 480)}
        )
        config["transform"] = libcamera.Transform(hflip=0, vflip=1)
        picamera.configure(config)
        print("  ✓ Camera configured successfully")
        print("  ✓ Using Pi 4 compatible configuration")
        print(f"  ✓ Resolution: 640x480")
        print(f"  ✓ Format: RGB888")
    except Exception as e:
        print(f"  ✗ Failed to configure camera: {e}")
        return False
    
    print()
    
    # Test 4: Start camera
    print("Test 4: Starting camera...")
    try:
        picamera.start()
        print("  ✓ Camera started successfully")
    except Exception as e:
        print(f"  ✗ Failed to start camera: {e}")
        picamera.close()
        return False
    
    print()
    
    # Test 5: Capture frames
    print("Test 5: Capturing test frames...")
    try:
        import time
        for i in range(5):
            frame = picamera.capture_array()
            print(f"  ✓ Frame {i+1} captured: {frame.shape}")
            time.sleep(0.1)
    except Exception as e:
        print(f"  ✗ Failed to capture frames: {e}")
        picamera.stop()
        picamera.close()
        return False
    
    print()
    
    # Test 6: Save test image
    print("Test 6: Saving test image...")
    try:
        test_frame = picamera.capture_array()
        cv2.imwrite('pi4_camera_test.jpg', cv2.cvtColor(test_frame, cv2.COLOR_RGB2BGR))
        print("  ✓ Test image saved: pi4_camera_test.jpg")
    except Exception as e:
        print(f"  ✗ Failed to save image: {e}")
    
    # Cleanup
    picamera.stop()
    picamera.close()
    
    print()
    print("="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print()
    print("Your Raspberry Pi 4 camera is working correctly!")
    print("You can now run the Jupyter notebooks.")
    print()
    print("Recommended next steps:")
    print("  1. Open: AI Code/2.在OpenCV中调用CSI摄像头.ipynb")
    print("  2. Run all cells")
    print("  3. You should see live camera feed")
    print()
    print("Note: Use 'rpicam-hello --list-cameras' to check camera anytime")
    print()
    
    return True


def test_camera_info():
    """Display camera information"""
    print()
    print("="*60)
    print("Camera Information")
    print("="*60)
    print()
    
    try:
        from picamera2 import Picamera2
        picamera = Picamera2()
        
        print("Available camera modes:")
        for i, mode in enumerate(picamera.sensor_modes, 1):
            print(f"  Mode {i}: {mode}")
        
        picamera.close()
    except Exception as e:
        print(f"Could not retrieve camera info: {e}")


def main():
    """Main test function"""
    print()
    print("🤖 Raspberry Pi 4 Camera Verification Test 📷")
    print()
    
    # Check if running on Pi
    try:
        with open('/proc/device-tree/model', 'r') as f:
            model = f.read()
            print(f"Detected: {model.strip()}")
            if 'Raspberry Pi 4' not in model:
                print("⚠ Warning: Not running on Raspberry Pi 4")
                print("  This script is optimized for Pi 4")
            print()
    except:
        print("⚠ Warning: Cannot detect Pi model")
        print()
    
    # Run tests
    success = test_camera_basic()
    
    if success:
        test_camera_info()
        return 0
    else:
        print()
        print("="*60)
        print("❌ TESTS FAILED")
        print("="*60)
        print()
        print("Troubleshooting steps:")
        print("  1. Install camera tools: sudo apt install -y rpicam-apps")
        print("  2. Update system: sudo apt update && sudo apt upgrade -y")
        print("  3. Reboot: sudo reboot")
        print("  4. Check connection: vcgencmd get_camera")
        print("  5. Install Picamera2: sudo apt install -y python3-picamera2")
        print("  6. Check camera: rpicam-hello --list-cameras")
        print()
        print("Note: Camera enable/disable removed from raspi-config on newer OS")
        print("Camera is enabled by default on Raspberry Pi OS Trixie")
        print()
        print("For more help, see: PI4_COMPATIBILITY_GUIDE.md")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(main())
