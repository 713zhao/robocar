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
from datetime import datetime
import json
import os

# Global variables
app = Flask(__name__)
robot = None
streaming = True
frame_lock = Lock()
current_frame = None
autonomous_mode = False
autonomous_thread = None

# Configuration file path
CONFIG_FILE = '/home/eric/makerobo_code/autonomous_config.json'

# Default autonomous algorithm configuration
DEFAULT_CONFIG = {
    'max_speed': 60,          # Maximum speed percentage
    'safe_distance': 70,      # Distance to start slowing down (cm)
    'stop_distance': 50,      # Distance to stop completely (cm)
    'resume_distance': 55,    # Distance to resume after stop (cm)
    'turn_speed': 20,         # Speed during turning (percentage)
    'buffer_size': 5,         # Moving average filter size
    'min_speed': 13,          # Minimum motor speed (percentage)
    'threshold_time_1': 2.0,  # Time before reducing to 60cm (seconds)
    'threshold_time_2': 4.0,  # Time before reducing to 55cm (seconds)
    'escape_time': 3.0,       # Time before escape maneuver (seconds)
    'escape_backup_time': 1.0,# Backup duration during escape (seconds)
    'speed_change_threshold': 5,   # Minimum speed difference to trigger change (%)
    'speed_change_interval': 0.2,  # Minimum time between speed changes (seconds)
    # Sound settings
    'sound_enable': True,           # Master sound enable/disable
    'sound_use_buzzer': False,      # Use buzzer for sounds (DISABLED - using wav files only)
    'sound_use_audio': True,        # Use audio files (requires speaker)
    'sound_startup': True,          # Startup/ready sound
    'sound_auto_start': True,       # Autonomous mode start
    'sound_auto_stop': True,        # Autonomous mode stop
    'sound_obstacle': True,         # Obstacle detected/stopping
    'sound_turn_start': True,       # Starting turn
    'sound_path_clear': True,       # Clear path found
    'sound_escape': True,           # Escape maneuver
    'sound_stuck': True             # Stuck/max turn duration
}

# Load configuration from file or use defaults
def load_config():
    """Load autonomous configuration from file"""
    global autonomous_config
    try:
        # Start with defaults
        autonomous_config = DEFAULT_CONFIG.copy()
        
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                saved_config = json.load(f)
                # Update defaults with saved values (preserves new parameters)
                autonomous_config.update(saved_config)
                print(f"✅ Loaded configuration from {CONFIG_FILE}")
                # Save back to add any new parameters
                save_config()
                return autonomous_config
        else:
            print(f"ℹ️  No config file found, using defaults")
            save_config()  # Save defaults for next time
            return autonomous_config
    except Exception as e:
        print(f"⚠️  Error loading config: {e}, using defaults")
        autonomous_config = DEFAULT_CONFIG.copy()
        return autonomous_config

def save_config():
    """Save autonomous configuration to file"""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(autonomous_config, f, indent=4)
        print(f"✅ Configuration saved to {CONFIG_FILE}")
        return True
    except Exception as e:
        print(f"❌ Error saving config: {e}")
        return False

def play_sound(sound_type, robot_instance=None):
    """
    Play sound based on type and configuration
    
    Args:
        sound_type: Type of sound event (startup, auto_start, obstacle, etc.)
        robot_instance: Robot instance for accessing buzzer (optional)
    """
    global autonomous_config
    
    # Check if sounds are enabled globally
    if not autonomous_config.get('sound_enable', True):
        return
    
    # Check if this specific sound is enabled
    sound_key = f'sound_{sound_type}'
    if not autonomous_config.get(sound_key, True):
        return
    
    # Buzzer patterns
    if autonomous_config.get('sound_use_buzzer', True) and robot_instance and hasattr(robot_instance, 'buzzer'):
        buzzer = robot_instance.buzzer
        
        if sound_type == 'startup':
            # Power-up sound: ascending beeps
            for freq in [0.05, 0.05, 0.05]:
                buzzer.beep(freq)
                time.sleep(0.05)
        
        elif sound_type == 'auto_start':
            # Start: quick triple beep
            for _ in range(3):
                buzzer.beep(0.08)
                time.sleep(0.05)
        
        elif sound_type == 'auto_stop':
            # Stop: descending beeps
            for freq in [0.08, 0.08]:
                buzzer.beep(freq)
                time.sleep(0.1)
        
        elif sound_type == 'obstacle':
            # Warning: double beep
            buzzer.beep(0.1)
            time.sleep(0.05)
            buzzer.beep(0.1)
        
        elif sound_type == 'turn_start':
            # Turn: single short beep
            buzzer.beep(0.05)
        
        elif sound_type == 'path_clear':
            # Success: rising pattern
            buzzer.beep(0.05)
            time.sleep(0.03)
            buzzer.beep(0.08)
        
        elif sound_type == 'escape':
            # Escape: urgent pattern
            for _ in range(4):
                buzzer.beep(0.05)
                time.sleep(0.04)
        
        elif sound_type == 'stuck':
            # Stuck: frustrated pattern
            for _ in range(2):
                buzzer.beep(0.15)
                time.sleep(0.1)
    
    # Audio file playback
    if autonomous_config.get('sound_use_audio', False):
        try:
            import subprocess
            audio_dir = '/home/eric/makerobo_code/sounds'
            audio_file = f'{audio_dir}/{sound_type}.wav'
            
            if os.path.exists(audio_file):
                # Play audio file through Bluetooth speaker (non-blocking)
                subprocess.Popen(['aplay', '-D', 'bluealsa:DEV=FC:58:FA:CE:09:2D', audio_file], 
                               stdout=subprocess.DEVNULL, 
                               stderr=subprocess.DEVNULL)
        except Exception as e:
            print(f"⚠️  Audio playback error: {e}")

# Autonomous algorithm configuration (loaded at startup)
autonomous_config = load_config()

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
            self.motors.stop()  # Ensure motors are stopped on startup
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
            
            # Play startup sound
            play_sound('startup', self)
            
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
                try:
                    # Use a thread with timeout to prevent hanging
                    import threading
                    result = [None]
                    
                    def get_reading():
                        result[0] = self.ultrasonic.get_distance()
                    
                    thread = threading.Thread(target=get_reading)
                    thread.daemon = True
                    thread.start()
                    thread.join(timeout=2.0)  # 2 second timeout per reading
                    
                    distance = result[0]
                    if distance is not None:
                        distances.append(distance)
                        print(f"   → Measurement {i+1}: {distance:.2f} cm")
                    else:
                        print(f"   → Measurement {i+1}: Failed (timeout or no response)")
                except Exception as read_err:
                    print(f"   → Measurement {i+1}: Error - {read_err}")
                time.sleep(0.2)
            
            if distances:
                avg_distance = sum(distances) / len(distances)
                print(f"   → Average distance: {avg_distance:.2f} cm")
                test_results['ultrasonic'] = True
                print("   ✅ Ultrasonic Sensor: OK")
            else:
                test_results['ultrasonic'] = False
                print("   ⚠️  Ultrasonic Sensor: No successful readings (check wiring)")
                print("   → Continuing anyway...")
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
        - Linear speed reduction from safe_distance to stop_distance
        - Distance filtering to avoid jumpy readings
        - Continuous turning until clear path found
        - Continue forward
        """
        global autonomous_mode, autonomous_config
        
        def debug_log(msg, level="INFO"):
            """Print timestamped debug message"""
            timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
            print(f"[{timestamp}] [{level}] {msg}")
        
        debug_log("🤖 Starting autonomous obstacle avoidance mode...", "SYSTEM")
        debug_log(f"📋 Config: max_speed={autonomous_config['max_speed']}%, safe={autonomous_config['safe_distance']}cm, stop={autonomous_config['stop_distance']}cm", "SYSTEM")
        
        # Play autonomous start sound
        play_sound('auto_start', self)
        
        # Distance filter buffer for smoothing
        distance_buffer = []
        
        # Error handling for sensor failures
        failed_readings = 0
        max_failed_readings = 10
        
        # State tracking
        is_stopped = False  # Track if we're in stopped state
        last_left_blocked = False
        last_right_blocked = False
        loop_count = 0  # Track loop iterations for debugging
        stuck_counter = 0  # Count how long we're stuck in hysteresis
        
        # Speed hysteresis tracking
        current_speed = autonomous_config['max_speed']
        last_speed_change_time = time.time()
        
        self.motors.set_speed(current_speed)
        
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
                current_buffer_size = autonomous_config['buffer_size']  # Allow dynamic updates
                if len(distance_buffer) > current_buffer_size:
                    distance_buffer.pop(0)
                
                # Calculate filtered distance
                distance = sum(distance_buffer) / len(distance_buffer)
                
                # Log current state every iteration with all details
                state_msg = f"D:{distance:.1f}cm (raw:{raw_distance:.1f}) | MotorSpeed:{self.motors.speed}% | Buffer:{len(distance_buffer)}/{autonomous_config['buffer_size']} | Stopped:{is_stopped} | AutoMode:{autonomous_mode}"
                print(f"\r{state_msg}", end="")
                
                # Check if we need to stop or turn (with hysteresis)
                if distance < autonomous_config['stop_distance']:
                    # Too close - MUST turn to find clear path
                    if not is_stopped:
                        # First time stopping at this obstacle
                        debug_log(f"🛑 STOPPING - Obstacle too close ({distance:.1f}cm < {autonomous_config['stop_distance']}cm)", "STOP")
                        play_sound('obstacle', self)
                        debug_log(f"   Calling motors.stop()...", "DEBUG")
                        self.motors.stop()
                        debug_log(f"   motors.stop() completed", "DEBUG")
                        is_stopped = True
                        debug_log(f"   State: is_stopped = True, autonomous_mode = {autonomous_mode}", "STATE")
                        time.sleep(0.3)
                    
                    # Check side sensors to determine best turn direction
                    debug_log(f"   Reading side sensors...", "DEBUG")
                    left_blocked = self.obstacle_sensors.read_left()
                    right_blocked = self.obstacle_sensors.read_right()
                    debug_log(f"   Side sensors - Left: {'BLOCKED' if left_blocked else 'CLEAR'}, Right: {'BLOCKED' if right_blocked else 'CLEAR'}", "SENSOR")
                    
                    # Determine turn direction based on side sensors
                    if left_blocked and right_blocked:
                        # Both sides blocked - reverse first
                        debug_log(f"⚠️  Both sides blocked - REVERSING first...", "TURN")
                        self.motors.set_speed(20)
                        debug_log(f"   Executing backward...", "DEBUG")
                        self.motors.backward()
                        time.sleep(0.5)
                        debug_log(f"   Stopping after reverse...", "DEBUG")
                        self.motors.stop()
                        time.sleep(0.2)
                        # After reversing, default to left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                        debug_log(f"   Will turn LEFT after reverse", "TURN")
                    elif right_blocked and not left_blocked:
                        # Right blocked, left clear - turn left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                        debug_log(f"🔄 Right blocked, turning LEFT to find clear path (target > {autonomous_config['safe_distance']}cm)", "TURN")
                    elif left_blocked and not right_blocked:
                        # Left blocked, right clear - turn right
                        turn_direction = 'right'
                        turn_function = self.motors.turn_right
                        debug_log(f"🔄 Left blocked, turning RIGHT to find clear path (target > {autonomous_config['safe_distance']}cm)", "TURN")
                    else:
                        # Both clear - default to left
                        turn_direction = 'left'
                        turn_function = self.motors.turn_left
                        debug_log(f"🔄 Both sides clear, turning LEFT (default) to find clear path (target > {autonomous_config['safe_distance']}cm)", "TURN")
                    
                    turn_speed = autonomous_config['turn_speed']
                    self.motors.set_speed(turn_speed)
                    debug_log(f"   Turn speed set to {turn_speed}%, direction: {turn_direction.upper()}", "DEBUG")
                    
                    # Continuous turning - start turning and keep measuring
                    debug_log(f"🔄 Starting continuous turn_{turn_direction}...", "TURN")
                    play_sound('turn_start', self)
                    turn_function()  # Start turning
                    
                    turn_duration = 0.0
                    max_turn_duration = 10.0  # Safety limit - 10 seconds of turning
                    check_interval = 0.1  # Check distance every 100ms
                    escape_attempted = False
                    last_check_time = time.time()
                    
                    # Progressive threshold - start at safe_distance, gradually accept less
                    clear_threshold = autonomous_config['safe_distance']
                    
                    while autonomous_mode and turn_duration < max_turn_duration:
                        current_time = time.time()
                        
                        # Check distance periodically while turning
                        if current_time - last_check_time >= check_interval:
                            turn_duration += check_interval
                            last_check_time = current_time
                            
                            # Progressive threshold reduction based on turn duration (using config)
                            threshold_1 = autonomous_config['threshold_time_1']
                            threshold_2 = autonomous_config['threshold_time_2']
                            if turn_duration <= threshold_1:
                                clear_threshold = autonomous_config['safe_distance']
                            elif turn_duration <= threshold_2:
                                clear_threshold = 60  # 60cm after threshold_1
                            elif turn_duration <= threshold_2 + 2.0:
                                clear_threshold = 55  # 55cm after threshold_2
                            else:
                                clear_threshold = autonomous_config['resume_distance']  # Minimum
                            
                            # Escape strategy - if stuck after escape_time, try backing up
                            escape_time = autonomous_config['escape_time']
                            if turn_duration > escape_time and turn_duration < escape_time + 0.5 and not escape_attempted:
                                debug_log(f"🚨 Still stuck after 3s - attempting escape maneuver", "ESCAPE")
                                play_sound('escape', self)
                                escape_attempted = True
                                # Stop current turn
                                self.motors.stop()
                                time.sleep(0.1)
                                # Back up
                                backup_time = autonomous_config['escape_backup_time']
                                debug_log(f"   Backing up {backup_time} second...", "ESCAPE")
                                self.motors.set_speed(25)
                                self.motors.backward()
                                time.sleep(backup_time)
                                self.motors.stop()
                                time.sleep(0.3)
                                # Switch direction
                                if turn_direction == 'left':
                                    debug_log(f"   Switching to continuous RIGHT turn", "ESCAPE")
                                    turn_function = self.motors.turn_right
                                    turn_direction = 'right'
                                else:
                                    debug_log(f"   Switching to continuous LEFT turn", "ESCAPE")
                                    turn_function = self.motors.turn_left
                                    turn_direction = 'left'
                                # Resume turning in new direction
                                self.motors.set_speed(autonomous_config['turn_speed'])
                                turn_function()
                                continue
                            
                            # Read distance while turning
                            new_raw_distance = self.ultrasonic.get_distance()
                            if new_raw_distance is not None:
                                # Update filter with new reading
                                distance_buffer.append(new_raw_distance)
                                if len(distance_buffer) > autonomous_config['buffer_size']:
                                    distance_buffer.pop(0)
                                new_distance = sum(distance_buffer) / len(distance_buffer)
                                
                                # Show progress
                                print(f"\r🔄 Turning {turn_direction}: {turn_duration:.1f}s | D:{new_distance:.1f}cm (target>{clear_threshold}cm)", end="")
                                
                                # Check if path is clear
                                if new_distance > clear_threshold:
                                    self.motors.stop()  # Stop turning
                                    debug_log(f"\n✅ Clear path found ({new_distance:.1f}cm > {clear_threshold}cm) after {turn_duration:.1f}s of turning", "SUCCESS")
                                    play_sound('path_clear', self)
                                    is_stopped = False  # Reset stopped state
                                    debug_log(f"   State: is_stopped = False, continuing forward", "STATE")
                                    break
                            else:
                                debug_log(f"\n⚠️  Sensor reading failed during continuous turn", "WARN")
                        
                        time.sleep(0.02)  # Small delay to avoid CPU overload
                    
                    # Safety check - if we exited loop without finding clear path
                    if turn_duration >= max_turn_duration:
                        self.motors.stop()
                        debug_log(f"\n⚠️  Max turn duration reached ({max_turn_duration}s) - stopping turn", "WARN")
                        play_sound('stuck', self)
                
                elif is_stopped and distance < autonomous_config['resume_distance']:
                    # In hysteresis zone - stay stopped but check if stuck
                    stuck_counter += 1
                    debug_log(f"⏸️  Hysteresis zone - staying stopped ({distance:.1f}cm, need > {autonomous_config['resume_distance']}cm) - stuck count: {stuck_counter}", "STATE")
                    
                    # If stuck for too long (10 iterations = ~5 seconds), force a turn
                    if stuck_counter > 10:
                        debug_log(f"🚨 STUCK in hysteresis for {stuck_counter} cycles - forcing turn!", "STUCK")
                        stuck_counter = 0
                        # Force back to the turning logic by setting distance below stop_distance
                        debug_log(f"   Forcing turn by treating as obstacle (distance < {autonomous_config['stop_distance']}cm)", "DEBUG")
                        # Don't just stay stopped - treat this as if we just hit the obstacle
                        is_stopped = False  # Will trigger turn logic in next iteration
                        continue
                    
                    debug_log(f"   Ensuring motors are stopped...", "DEBUG")
                    self.motors.stop()
                    time.sleep(0.5)  # Wait longer before re-checking
                
                elif distance < autonomous_config['safe_distance']:
                    # Linear speed reduction between stop_distance and safe_distance
                    # Speed range: 0% at 50cm to 30% at 70cm
                    is_stopped = False  # Reset stopped state when we start moving
                    stuck_counter = 0  # Reset stuck counter when moving
                    
                    speed_range = autonomous_config['max_speed'] - 0
                    distance_range = autonomous_config['safe_distance'] - autonomous_config['stop_distance']
                    speed = int(((distance - autonomous_config['stop_distance']) / distance_range) * speed_range)
                    speed = max(0, min(autonomous_config['max_speed'], speed))  # Clamp between 0 and max_speed
                    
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
                    min_speed = autonomous_config['min_speed']
                    if speed > 0 and speed < min_speed:
                        old_speed = speed
                        speed = min_speed
                        debug_log(f"   Speed {old_speed}% < minimum, adjusted to {min_speed}%", "DEBUG")
                    
                    # Apply speed hysteresis to prevent frequent changes
                    speed_diff = abs(speed - current_speed)
                    time_since_change = time.time() - last_speed_change_time
                    speed_threshold = autonomous_config.get('speed_change_threshold', 5)
                    time_threshold = autonomous_config.get('speed_change_interval', 0.2)
                    
                    # Only change speed if:
                    # 1. Difference is significant AND enough time passed, OR
                    # 2. Emergency slowdown (speed < current - for safety)
                    should_change = (
                        (speed_diff >= speed_threshold and time_since_change >= time_threshold) or
                        (speed < current_speed - speed_threshold)  # Allow immediate slowdown for safety
                    )
                    
                    debug_log(f"⚠️  Slowdown zone: D={distance:.1f}cm, CalcSpeed={speed}%, CurrentSpeed={current_speed}%, L={left_blocked}, R={right_blocked}", "SLOW")
                    
                    if speed == 0:
                        # Should not happen here, but safety check
                        debug_log(f"   ⚠️  Speed calculated as 0% in slowdown zone! Stopping.", "WARN")
                        self.motors.stop()
                        is_stopped = True
                        current_speed = 0
                        last_speed_change_time = time.time()
                        debug_log(f"   State: is_stopped = True", "STATE")
                    else:
                        if should_change and speed != current_speed:
                            debug_log(f"   Setting motor speed: {current_speed}% -> {speed}% (diff={speed_diff}%, time={time_since_change:.2f}s)", "DEBUG")
                            self.motors.set_speed(speed)
                            current_speed = speed
                            last_speed_change_time = time.time()
                        debug_log(f"   Executing forward() at {current_speed}%", "DEBUG")
                        self.motors.forward()
                    
                else:
                    # Safe distance - normal speed
                    is_stopped = False  # Reset stopped state when we start moving
                    stuck_counter = 0  # Reset stuck counter when moving
                    
                    # Check side sensors even at safe distance
                    left_blocked = self.obstacle_sensors.read_left()
                    right_blocked = self.obstacle_sensors.read_right()
                    
                    # Adjust speed if tight space detected
                    target_speed = autonomous_config['max_speed']
                    if left_blocked or right_blocked:
                        target_speed = int(autonomous_config['max_speed'] * 0.8)  # Reduce to 80% if in tight space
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
                        # Apply speed hysteresis to prevent frequent changes
                        speed_diff = abs(target_speed - current_speed)
                        time_since_change = time.time() - last_speed_change_time
                        speed_threshold = autonomous_config.get('speed_change_threshold', 5)
                        time_threshold = autonomous_config.get('speed_change_interval', 0.2)
                        
                        # Only change speed if difference is significant AND enough time passed
                        should_change = (speed_diff >= speed_threshold and time_since_change >= time_threshold)
                        
                        if should_change:
                            debug_log(f"✅ Clear path: D={distance:.1f}cm, Speed: {current_speed}%->{target_speed}%, L={left_blocked}, R={right_blocked}, diff={speed_diff}%, time={time_since_change:.2f}s", "NORMAL")
                            self.motors.set_speed(target_speed)
                            current_speed = target_speed
                            last_speed_change_time = time.time()
                    # Only log forward command occasionally to reduce spam
                    if loop_count % 20 == 0:
                        debug_log(f"   Executing forward() at {current_speed}%", "DEBUG")
                    self.motors.forward()
                
                loop_count += 1  # Increment loop counter
                time.sleep(0.05)  # Loop delay
                
        except Exception as e:
            print(f"\n❌ Error in obstacle avoidance: {e}")
        finally:
            print("\n🛑 Stopping autonomous mode...")
            play_sound('auto_stop', self)
            self.motors.stop()
    
    def cleanup(self):
        """Clean up all hardware resources"""
        print("\n\n🔧 Cleaning up hardware...")
        
        # Stop motors FIRST for safety
        if hasattr(self, 'motors'):
            print("   🛑 Stopping motors...")
            self.motors.stop()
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
        
        # GPIO cleanup should be last
        try:
            GPIO.cleanup()
        except:
            pass  # Already cleaned up
        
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

@app.route('/config')
def config_control():
    """Get or set autonomous algorithm configuration"""
    global autonomous_config
    
    try:
        action = request.args.get('action', 'get')
        
        if action == 'get':
            return {'status': 'ok', 'config': autonomous_config}
        
        elif action == 'set':
            # Update specific parameter
            param = request.args.get('param')
            value = request.args.get('value')
            
            if not param or value is None:
                return {'status': 'error', 'message': 'Missing param or value'}
            
            if param not in autonomous_config:
                return {'status': 'error', 'message': f'Unknown parameter: {param}'}
            
            # Convert to appropriate type
            if param.startswith('sound_'):
                # Boolean parameters for sound settings
                autonomous_config[param] = value.lower() in ['true', '1', 'yes', 'on']
            elif param in ['threshold_time_1', 'threshold_time_2', 'escape_time', 'escape_backup_time', 'speed_change_interval']:
                autonomous_config[param] = float(value)
            else:
                autonomous_config[param] = int(value)
            
            # Save to file
            if save_config():
                return {'status': 'ok', 'param': param, 'value': autonomous_config[param], 'saved': True}
            else:
                return {'status': 'ok', 'param': param, 'value': autonomous_config[param], 'saved': False, 'message': 'Value updated but failed to save to file'}
        
        elif action == 'reset':
            # Reset to defaults
            autonomous_config.update(DEFAULT_CONFIG.copy())
            
            # Save to file
            if save_config():
                return {'status': 'ok', 'message': 'Config reset to defaults and saved', 'config': autonomous_config, 'saved': True}
            else:
                return {'status': 'ok', 'message': 'Config reset to defaults but failed to save', 'config': autonomous_config, 'saved': False}
        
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
    # Stop motors immediately for safety
    if robot and hasattr(robot, 'motors'):
        print("   🛑 Emergency stop - motors stopping...")
        robot.motors.stop()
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
