#!/usr/bin/env python3
"""
Camera Example - Face Detection
Demonstrates using the camera for face detection
"""

from robot_car_oop import RobotCar
import time

def main():
    print("=" * 60)
    print("  Camera Face Detection Example")
    print("=" * 60)
    
    # Initialize robot with camera
    robot = RobotCar(enable_camera=True, enable_lcd=True, enable_dht=False)
    
    if not robot.camera:
        print("❌ Camera not available!")
        return
    
    try:
        # First, take a test photo
        print("\n📸 Taking test photo in 3 seconds...")
        time.sleep(3)
        robot.capture_photo("test_photo.jpg")
        time.sleep(1)
        
        # Run face detection
        print("\n👤 Starting face detection for 30 seconds...")
        print("Position faces in front of camera")
        print("Press Ctrl+C to stop early\n")
        
        robot.face_detection_mode(duration=30)
        
        print("\n✅ Face detection complete!")
        print("Check saved images: face_*.jpg\n")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
    
    finally:
        robot.cleanup()
        print("\n👋 Done!\n")

if __name__ == "__main__":
    main()
