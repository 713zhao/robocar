#!/usr/bin/env python3
"""
Main Robot Control Program
Initializes all hardware, runs self-test, and starts video streaming
"""

import sys
sys.path.insert(0, '/home/eric/makerobo_code')

import RPi.GPIO as GPIO
from components.motor_controller import MotorController
from components.obstacle_sensor import ObstacleSensor
from components.ultrasonic_sensor import UltrasonicSensor
from components.buzzer import Buzzer
from components.camera import Camera
from components.camera_servo import CameraServo
from flask import Flask, Response, render_template, request
import cv2
import time
from threading import Thread, Lock
import signal

# Global variables
app = Flask(__name__)
robot = None
streaming = True
frame_lock = Lock()
current_frame = None

class Robot:
    """Main robot controller"""
    
    def __init__(self):
        """Initialize all hardware components"""
        print("\n🤖 ROBOT INITIALIZATION")
        print("=" * 60)
        
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        self.initialized = False
        self.components_status = {}
        
        # Initialize components
        print("\n📋 Initializing hardware components...")
        
        try:
            print("\n1. Motors (PCA9685 I2C)...")
            self.motors = MotorController()
            self.components_status['motors'] = True
            
            print("\n2. Obstacle Sensors (GPIO 12, 16)...")
            self.obstacle_sensors = ObstacleSensor(left_pin=12, right_pin=16)
            self.components_status['obstacle_sensors'] = True
            
            print("\n3. Ultrasonic Sensor (GPIO 20, 21)...")
            self.ultrasonic = UltrasonicSensor(trigger_pin=20, echo_pin=21)
            self.components_status['ultrasonic'] = True
            
            print("\n4. Buzzer (GPIO 17)...")
            self.buzzer = Buzzer(pin=17)
            self.components_status['buzzer'] = True
            
            print("\n5. Camera (OV5647)...")
            self.camera = Camera(resolution=(640, 480))
            self.components_status['camera'] = True
            
            print("\n6. Camera Servos (PCA9685 Ch 9, 10)...")
            self.camera_servo = CameraServo(pan_channel=10, tilt_channel=9)
            self.components_status['camera_servo'] = True
            
            self.initialized = True
            
            print("\n" + "=" * 60)
            print("✅ All hardware initialized successfully!")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ Initialization error: {e}")
            self.initialized = False
    
    def self_test(self):
        """Run hardware self-test"""
        print("\n\n🔍 HARDWARE SELF-TEST")
        print("=" * 60)
        
        if not self.initialized:
            print("❌ Cannot run self-test - initialization failed")
            return False
        
        test_results = {}
        
        # Test 1: Buzzer
        print("\n1️⃣  Testing Buzzer...")
        try:
            self.buzzer.beep(0.2)
            time.sleep(0.3)
            self.buzzer.beep(0.2)
            test_results['buzzer'] = True
            print("   ✅ Buzzer: OK")
        except Exception as e:
            test_results['buzzer'] = False
            print(f"   ❌ Buzzer: FAILED - {e}")
        
        time.sleep(0.5)
        
        # Test 2: Camera
        print("\n2️⃣  Testing Camera...")
        try:
            frame = self.camera.capture_frame()
            if frame is not None:
                test_results['camera'] = True
                print("   ✅ Camera: OK")
            else:
                test_results['camera'] = False
                print("   ❌ Camera: FAILED - No frame")
        except Exception as e:
            test_results['camera'] = False
            print(f"   ❌ Camera: FAILED - {e}")
        
        time.sleep(0.5)
        
        # Test 3: Camera Servos
        print("\n3️⃣  Testing Camera Servos...")
        try:
            print("   → Center position")
            self.camera_servo.center(smooth=True)
            time.sleep(1)
            
            print("   → Pan left")
            self.camera_servo.set_pan(120, smooth=True, speed=2)
            time.sleep(1)
            
            print("   → Pan right")
            self.camera_servo.set_pan(60, smooth=True, speed=2)
            time.sleep(1)
            
            print("   → Center")
            self.camera_servo.center(smooth=True)
            
            test_results['camera_servo'] = True
            print("   ✅ Camera Servos: OK")
        except Exception as e:
            test_results['camera_servo'] = False
            print(f"   ❌ Camera Servos: FAILED - {e}")
        
        time.sleep(0.5)
        
        # Test 4: Obstacle Sensors
        print("\n4️⃣  Testing Obstacle Sensors...")
        try:
            left, right = self.obstacle_sensors.read_both()
            direction = self.obstacle_sensors.get_obstacle_direction()
            print(f"   → Left: {'Detected' if left else 'Clear'}")
            print(f"   → Right: {'Detected' if right else 'Clear'}")
            print(f"   → Direction: {direction}")
            test_results['obstacle_sensors'] = True
            print("   ✅ Obstacle Sensors: OK")
        except Exception as e:
            test_results['obstacle_sensors'] = False
            print(f"   ❌ Obstacle Sensors: FAILED - {e}")
        
        time.sleep(0.5)
        
        # Test 5: Ultrasonic Sensor
        print("\n5️⃣  Testing Ultrasonic Sensor...")
        try:
            distances = []
            print("   → Taking 3 distance measurements...")
            for i in range(3):
                distance = self.ultrasonic.get_distance()
                if distance is not None:
                    distances.append(distance)
                    print(f"   → Measurement {i+1}: {distance:.2f} cm")
                else:
                    print(f"   → Measurement {i+1}: Failed")
                time.sleep(0.2)
            
            if distances:
                avg_distance = sum(distances) / len(distances)
                print(f"   → Average distance: {avg_distance:.2f} cm")
                test_results['ultrasonic'] = True
                print("   ✅ Ultrasonic Sensor: OK")
            else:
                test_results['ultrasonic'] = False
                print("   ❌ Ultrasonic Sensor: FAILED - No readings")
        except Exception as e:
            test_results['ultrasonic'] = False
            print(f"   ❌ Ultrasonic Sensor: FAILED - {e}")
        
        time.sleep(0.5)
        
        # Test 6: Motors (safe test - no movement)
        print("\n6️⃣  Testing Motors (signal test only)...")
        try:
            print("   → Setting speed to 10%")
            self.motors.set_speed(10)
            
            print("   → Forward signal (0.5s)")
            self.motors.forward(0.5)
            
            print("   → Stop")
            self.motors.stop()
            
            test_results['motors'] = True
            print("   ✅ Motors: OK")
        except Exception as e:
            test_results['motors'] = False
            print(f"   ❌ Motors: FAILED - {e}")
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 SELF-TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(test_results.values())
        total = len(test_results)
        
        for component, status in test_results.items():
            status_icon = "✅" if status else "❌"
            print(f"  {status_icon} {component.replace('_', ' ').title()}")
        
        print(f"\nResult: {passed}/{total} tests passed")
        
        # Sound feedback
        if passed == total:
            print("\n🎉 All tests passed!")
            for _ in range(3):
                self.buzzer.beep(0.1)
                time.sleep(0.1)
        else:
            print("\n⚠️  Some tests failed!")
            self.buzzer.beep(1.0)
        
        print("=" * 60)
        
        return passed == total
    
    def cleanup(self):
        """Clean up all hardware resources"""
        print("\n\n🔧 Cleaning up hardware...")
        
        if hasattr(self, 'motors'):
            self.motors.cleanup()
        if hasattr(self, 'camera_servo'):
            self.camera_servo.cleanup()
        if hasattr(self, 'camera'):
            self.camera.cleanup()
        if hasattr(self, 'obstacle_sensors'):
            self.obstacle_sensors.cleanup()
        if hasattr(self, 'ultrasonic'):
            self.ultrasonic.cleanup()
        if hasattr(self, 'buzzer'):
            self.buzzer.cleanup()
        
        GPIO.cleanup()
        print("✅ Cleanup complete")

# Video streaming functions
def capture_frames():
    """Background thread to capture frames"""
    global current_frame, streaming, robot
    
    while streaming and robot and robot.camera:
        try:
            frame = robot.camera.capture_frame()
            if frame is not None:
                with frame_lock:
                    current_frame = frame.copy()
            time.sleep(0.033)  # ~30 FPS
        except Exception as e:
            print(f"Frame capture error: {e}")
            time.sleep(0.1)

def generate_frames():
    """Generate MJPEG stream"""
    global current_frame, streaming
    
    while streaming:
        with frame_lock:
            if current_frame is None:
                time.sleep(0.033)
                continue
            frame = current_frame.copy()
        
        # Add overlay info
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Add obstacle sensor status
        if robot:
            left, right = robot.obstacle_sensors.read_both()
            left_text = "L:DETECT" if left else "L:CLEAR"
            right_text = "R:DETECT" if right else "R:CLEAR"
            
            cv2.putText(frame, left_text, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if not left else (0, 0, 255), 2)
            cv2.putText(frame, right_text, (150, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0) if not right else (0, 0, 255), 2)
            
            # Add ultrasonic distance
            distance = robot.ultrasonic.get_distance()
            if distance is not None:
                distance_text = f"Distance: {distance:.1f}cm"
                color = (0, 255, 0) if distance > 20 else (0, 165, 255) if distance > 10 else (0, 0, 255)
            else:
                distance_text = "Distance: ---"
                color = (128, 128, 128)
            
            cv2.putText(frame, distance_text, (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Encode frame as JPEG
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            continue
            
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        time.sleep(0.033)

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/set_speed')
def set_speed():
    """Set motor speed"""
    try:
        speed = int(request.args.get('value', 50))
        if robot and robot.motors:
            robot.motors.set_speed(speed)
            return {'status': 'ok', 'speed': speed}
        return {'status': 'error', 'message': 'Robot not initialized'}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@app.route('/motor')
def motor_control():
    """Motor control commands"""
    try:
        cmd = request.args.get('cmd', 'stop')
        if not robot or not robot.motors:
            return {'status': 'error', 'message': 'Robot not initialized'}
        
        if cmd == 'forward':
            robot.motors.forward()
        elif cmd == 'backward':
            robot.motors.backward()
        elif cmd == 'left':
            robot.motors.turn_left()
        elif cmd == 'right':
            robot.motors.turn_right()
        elif cmd == 'stop':
            robot.motors.stop()
        else:
            return {'status': 'error', 'message': 'Unknown command'}
        
        return {'status': 'ok', 'command': cmd}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

@app.route('/servo')
def servo_control():
    """Camera servo control"""
    try:
        axis = request.args.get('axis', 'pan')
        angle = int(request.args.get('angle', 90))
        speed = int(request.args.get('speed', 5))
        
        if not robot or not robot.camera_servo:
            return {'status': 'error', 'message': 'Robot not initialized'}
        
        if axis == 'pan':
            robot.camera_servo.set_pan(angle, smooth=True, speed=speed)
        elif axis == 'tilt':
            robot.camera_servo.set_tilt(angle, smooth=True, speed=speed)
        elif axis == 'center':
            robot.camera_servo.center(smooth=True)
        else:
            return {'status': 'error', 'message': 'Unknown axis'}
        
        return {'status': 'ok', 'axis': axis, 'angle': angle, 'speed': speed}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    global streaming, robot
    print("\n\n⚠️  Shutdown signal received...")
    streaming = False
    if robot:
        robot.cleanup()
    sys.exit(0)

if __name__ == '__main__':
    signal.signal(signal.SIGINT, signal_handler)
    
    print("\n" + "=" * 60)
    print("🤖 ROBOT CAR MAIN PROGRAM")
    print("=" * 60)
    
    # Step 1: Initialize hardware
    robot = Robot()
    
    if not robot.initialized:
        print("\n❌ Initialization failed. Exiting...")
        sys.exit(1)
    
    # Step 2: Run self-test
    robot.self_test()
    
    # Step 3: Start video streaming
    print("\n\n📹 STARTING VIDEO STREAMING SERVER")
    print("=" * 60)
    
    import socket
    hostname = socket.gethostname()
    host_ip = socket.gethostbyname(hostname)
    
    print(f"\n✅ Video stream server starting...")
    print(f"   URL: http://{host_ip}:5000")
    print(f"\n📱 Open this URL in your PC's web browser")
    print(f"   Press Ctrl+C to shutdown\n")
    
    # Start frame capture thread
    capture_thread = Thread(target=capture_frames, daemon=True)
    capture_thread.start()
    
    # Ready beep
    robot.buzzer.beep(0.1)
    time.sleep(0.2)
    robot.buzzer.beep(0.1)
    
    try:
        app.run(host='0.0.0.0', port=5000, threaded=True, debug=False)
    except KeyboardInterrupt:
        pass
    finally:
        streaming = False
        if robot:
            robot.cleanup()
