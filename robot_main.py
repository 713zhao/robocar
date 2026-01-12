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
autonomous_mode = False
autonomous_thread = None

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
    
    def obstacle_avoidance_loop(self):
        """
        Autonomous obstacle avoidance algorithm:
        - Linear speed reduction from 70cm (30% speed) to 50cm (0% stop)
        - Distance filtering to avoid jumpy readings
        - Turn left in 10-degree increments until distance > 70cm
        - Continue forward
        """
        global autonomous_mode
        
        print("\n🤖 Starting autonomous obstacle avoidance mode...")
        
        # Distance filter buffer for smoothing
        distance_buffer = []
        buffer_size = 5
        
        # Speed thresholds
        max_speed = 30  # Speed at distances > 70cm
        safe_distance = 70  # Start reducing speed
        stop_distance = 50  # Complete stop
        resume_distance = 55  # Resume after stopping (hysteresis)
        
        # Error handling for sensor failures
        failed_readings = 0
        max_failed_readings = 10
        
        # State tracking
        is_stopped = False  # Track if we're in stopped state
        last_left_blocked = False
        last_right_blocked = False
        
        self.motors.set_speed(max_speed)
        
        try:
            while autonomous_mode:
                # Get distance from ultrasonic sensor
                raw_distance = self.ultrasonic.get_distance()
                
                if raw_distance is None:
                    # No reading - sensor may be failing
                    failed_readings += 1
                    print(f"\n⚠️  WARNING: Ultrasonic sensor reading failed ({failed_readings}/{max_failed_readings})")
                    
                    if failed_readings >= max_failed_readings:
                        print(f"\n❌ ERROR: Ultrasonic sensor failed {max_failed_readings} times!")
                        print("🛑 STOPPING and DISABLING autonomous mode for safety")
                        self.motors.stop()
                        autonomous_mode = False
                        self.buzzer.beep(0.2)
                        time.sleep(0.1)
                        self.buzzer.beep(0.2)
                        time.sleep(0.1)
                        self.buzzer.beep(0.2)
                        break
                    
                    # Stop and wait
                    self.motors.stop()
                    time.sleep(0.2)
                    continue
                
                # Reset failed readings counter on successful read
                if failed_readings > 0:
                    print(f"✅ Sensor recovered after {failed_readings} failed readings")
                failed_readings = 0
                
                # Apply distance filter (moving average)
                distance_buffer.append(raw_distance)
                if len(distance_buffer) > buffer_size:
                    distance_buffer.pop(0)
                
                # Calculate filtered distance
                distance = sum(distance_buffer) / len(distance_buffer)
                
                print(f"Distance: {distance:.1f}cm (raw: {raw_distance:.1f}cm) | Speed: {self.motors.speed}% | Buffer: {len(distance_buffer)} | Stopped: {is_stopped}", end="\r")
                
                # Check if we need to stop or turn (with hysteresis)
                if distance < stop_distance:
                    # Too close - MUST turn to find clear path
                    if not is_stopped:
                        # First time stopping at this obstacle
                        print(f"\n🛑 STOPPING - Obstacle too close ({distance:.1f}cm < {stop_distance}cm)")
                        self.motors.stop()
                        is_stopped = True
                        print(f"   DEBUG: Motor stopped, is_stopped = True")
                        self.buzzer.beep(0.1)  # Warning beep
                        time.sleep(0.3)
                    
                    # Check side sensors to determine best turn direction
                    left_blocked = self.obstacle_sensors.read_left()
                    right_blocked = self.obstacle_sensors.read_right()
                    print(f"   DEBUG: Side sensors - Left: {'BLOCKED' if left_blocked else 'CLEAR'}, Right: {'BLOCKED' if right_blocked else 'CLEAR'}")
                    
                    # Determine turn direction based on side sensors
                    if left_blocked and right_blocked:
                        # Both sides blocked - reverse first
                        print(f"\n⚠️  Both sides blocked - REVERSING first...")
                        self.motors.set_speed(20)
                        self.motors.backward()
                        time.sleep(0.5)
                        self.motors.stop()
                        time.sleep(0.2)
                        # After reversing, default to left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                    elif right_blocked and not left_blocked:
                        # Right blocked, left clear - turn left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                        print(f"\n🔄 Right blocked, turning LEFT to find clear path (target > {safe_distance}cm)...")
                    elif left_blocked and not right_blocked:
                        # Left blocked, right clear - turn right
                        turn_direction = 'right'
                        turn_function = self.motors.turn_right
                        print(f"\n🔄 Left blocked, turning RIGHT to find clear path (target > {safe_distance}cm)...")
                    else:
                        # Both clear - default to left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                        print(f"\n🔄 Both sides clear, turning LEFT (default) to find clear path (target > {safe_distance}cm)...")
                    
                    self.motors.set_speed(20)  # Set speed to 20% for turning
                    print(f"   DEBUG: Turn speed set to 20%, direction: {turn_direction.upper()}")
                    
                    turn_count = 0
                    while autonomous_mode:
                        turn_count += 1
                        print(f"   DEBUG: Turn iteration {turn_count}")
                        
                        # Turn for ~10 degrees (0.15s at turn speed)
                        turn_function()
                        time.sleep(0.15)
                        self.motors.stop()
                        time.sleep(0.2)
                        
                        # Check distance again
                        new_raw_distance = self.ultrasonic.get_distance()
                        if new_raw_distance is not None:
                            # Update filter with new reading
                            distance_buffer.append(new_raw_distance)
                            if len(distance_buffer) > buffer_size:
                                distance_buffer.pop(0)
                            new_distance = sum(distance_buffer) / len(distance_buffer)
                            
                            print(f"   Checking... {new_distance:.1f}cm (raw: {new_raw_distance:.1f}cm)", end="\r")
                            
                            if new_distance > safe_distance:
                                print(f"\n✅ Clear path found ({new_distance:.1f}cm > {safe_distance}cm) after {turn_count} turns")
                                self.buzzer.beep(0.05)
                                time.sleep(0.05)
                                self.buzzer.beep(0.05)
                                is_stopped = False  # Reset stopped state
                                break
                        else:
                            print(f"\n   ⚠️  WARNING: Sensor reading failed during turn")
                        
                        time.sleep(0.1)
                
                elif is_stopped and distance < resume_distance:
                    # In hysteresis zone - stay stopped but check if stuck
                    print(f"\n⏸️  Staying stopped - waiting for clearance ({distance:.1f}cm, need > {resume_distance}cm)")
                    self.motors.stop()
                    time.sleep(0.5)  # Wait longer before re-checking
                
                elif distance < safe_distance:
                    # Linear speed reduction between stop_distance and safe_distance
                    # Speed range: 0% at 50cm to 30% at 70cm
                    is_stopped = False  # Reset stopped state when we start moving
                    
                    speed_range = max_speed - 0
                    distance_range = safe_distance - stop_distance
                    speed = int(((distance - stop_distance) / distance_range) * speed_range)
                    speed = max(0, min(max_speed, speed))  # Clamp between 0 and max_speed
                    
                    # Check side sensors and adjust speed if needed
                    left_blocked = self.obstacle_sensors.read_left()
                    right_blocked = self.obstacle_sensors.read_right()
                    
                    # Reduce speed further if side obstacles detected
                    if left_blocked or right_blocked:
                        speed = max(13, int(speed * 0.7))  # Reduce to 70% of calculated speed
                        if left_blocked != last_left_blocked or right_blocked != last_right_blocked:
                            side_status = []
                            if left_blocked: side_status.append("LEFT")
                            if right_blocked: side_status.append("RIGHT")
                            print(f"\n⚠️  Side obstacle: {' & '.join(side_status)} - Reducing speed to {speed}%")
                            last_left_blocked = left_blocked
                            last_right_blocked = right_blocked
                    
                    # Enforce minimum speed of 13% unless stopping completely
                    min_speed = 13
                    if speed > 0 and speed < min_speed:
                        speed = min_speed
                    
                    print(f"\n⚠️  Obstacle detected ({distance:.1f}cm) - Calculated speed: {speed}%")
                    print(f"   DEBUG: Distance < {safe_distance}cm, in slow-down zone")
                    
                    if speed == 0:
                        # Should not happen here, but safety check
                        print(f"   DEBUG: Speed is 0%, stopping instead of moving forward!")
                        self.motors.stop()
                        is_stopped = True
                    else:
                        if self.motors.speed != speed:
                            print(f"   DEBUG: Setting motor speed to {speed}%")
                            self.motors.set_speed(speed)
                        print(f"   DEBUG: Moving forward at {speed}%")
                        self.motors.forward()
                    
                else:
                    # Safe distance - normal speed
                    is_stopped = False  # Reset stopped state when we start moving
                    
                    # Check side sensors even at safe distance
                    left_blocked = self.obstacle_sensors.read_left()
                    right_blocked = self.obstacle_sensors.read_right()
                    
                    # Adjust speed if tight space detected
                    target_speed = max_speed
                    if left_blocked or right_blocked:
                        target_speed = int(max_speed * 0.8)  # Reduce to 80% if in tight space
                        if left_blocked != last_left_blocked or right_blocked != last_right_blocked:
                            side_status = []
                            if left_blocked: side_status.append("LEFT")
                            if right_blocked: side_status.append("RIGHT")
                            print(f"\n⚠️  Tight space detected: {' & '.join(side_status)} - Cautious speed: {target_speed}%")
                            last_left_blocked = left_blocked
                            last_right_blocked = right_blocked
                    else:
                        # Reset side sensor tracking when clear
                        if last_left_blocked or last_right_blocked:
                            last_left_blocked = False
                            last_right_blocked = False
                    
                    if self.motors.speed != target_speed:
                        print(f"\n✅ Path clear ({distance:.1f}cm > {safe_distance}cm) - Speed: {target_speed}%")
                        print(f"   DEBUG: Setting motor speed to {target_speed}%")
                        self.motors.set_speed(target_speed)
                    print(f"   DEBUG: Moving forward at {target_speed}%")
                    self.motors.forward()
                
                time.sleep(0.05)  # Loop delay
                
        except Exception as e:
            print(f"\n❌ Error in obstacle avoidance: {e}")
        finally:
            print("\n🛑 Stopping autonomous mode...")
            self.motors.stop()
    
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

@app.route('/autonomous')
def autonomous_control():
    """Enable/disable autonomous obstacle avoidance mode"""
    global autonomous_mode, autonomous_thread
    
    try:
        action = request.args.get('action', 'status')
        
        if not robot or not robot.motors or not robot.ultrasonic:
            return {'status': 'error', 'message': 'Robot not initialized'}
        
        if action == 'start':
            if not autonomous_mode:
                autonomous_mode = True
                autonomous_thread = Thread(target=robot.obstacle_avoidance_loop, daemon=True)
                autonomous_thread.start()
                return {'status': 'ok', 'autonomous_mode': True, 'message': 'Autonomous mode started'}
            else:
                return {'status': 'ok', 'autonomous_mode': True, 'message': 'Already in autonomous mode'}
                
        elif action == 'stop':
            if autonomous_mode:
                autonomous_mode = False
                time.sleep(0.3)  # Give thread time to stop
                robot.motors.stop()
                return {'status': 'ok', 'autonomous_mode': False, 'message': 'Autonomous mode stopped'}
            else:
                return {'status': 'ok', 'autonomous_mode': False, 'message': 'Already stopped'}
                
        elif action == 'status':
            return {'status': 'ok', 'autonomous_mode': autonomous_mode}
        
        else:
            return {'status': 'error', 'message': 'Unknown action'}
            
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    global streaming, robot, autonomous_mode
    print("\n\n⚠️  Shutdown signal received...")
    autonomous_mode = False  # Stop autonomous mode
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
    
    # Start autonomous mode by default
    print("\n🤖 Starting autonomous mode by default...")
    autonomous_mode = True
    autonomous_thread = Thread(target=robot.obstacle_avoidance_loop, daemon=True)
    autonomous_thread.start()
    print("✅ Autonomous mode enabled")
    
    try:
        app.run(host='0.0.0.0', port=5000, threaded=True, debug=False)
    except KeyboardInterrupt:
        pass
    finally:
        streaming = False
        if robot:
            robot.cleanup()
