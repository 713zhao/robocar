#!/usr/bin/env python3
"""
Raspberry Pi 4 Robot Car - Object-Oriented Architecture
Created: January 2, 2026
Compatible with: Pi 4, Pi OS Lite (Debian Trixie)

Main robot car class that integrates all components using OOP principles.
"""

import RPi.GPIO as GPIO
import time
import threading
from typing import Optional
import signal
import sys

# Import component classes
from components.motor_controller import MotorController
from components.ultrasonic_sensor import UltrasonicSensor
from components.buzzer import Buzzer
from components.camera import Camera
from components.lcd_display import LCDDisplay
from components.dht11_sensor import DHT11Sensor
from components.voice_controller import VoiceController


class RobotCar:
    """
    Main robot car class using composition of component objects
    Follows OOP principles with separation of concerns
    """
    
    def __init__(self, enable_camera: bool = False, enable_lcd: bool = False, 
                 enable_dht: bool = False, enable_voice: bool = False):
        """
        Initialize robot car with selected components
        
        Args:
            enable_camera: Enable Pi Camera module
            enable_lcd: Enable LCD display
            enable_dht: Enable DHT11 sensor
            enable_voice: Enable Voice Control
        """
        print("=" * 60)
        print("  🤖 RASPBERRY PI 4 ROBOT CAR - OOP Architecture")
        print("=" * 60)
        print("\nInitializing components...")
        
        # Setup GPIO mode
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        
        # Initialize core components (always enabled)
        self.motors = MotorController(
            left_forward=23,
            left_backward=24,
            left_enable=25,
            right_forward=27,
            right_backward=22,
            right_enable=12
        )
        
        self.ultrasonic = UltrasonicSensor(
            trigger_pin=20,
            echo_pin=21
        )
        
        self.buzzer = Buzzer(pin=26)
        
        # Initialize optional components
        self.camera = Camera() if enable_camera else None
        self.lcd = LCDDisplay(address=0x27) if enable_lcd else None
        self.dht = DHT11Sensor(pin=4) if enable_dht else None
        
        # Initialize voice controller
        self.voice_controller = None
        if enable_voice:
            try:
                self.voice_controller = VoiceController(robot=self)
                self.voice_controller.start()
            except Exception as e:
                print(f"⚠️ Failed to initialize voice controller: {e}")
        
        # Thread safety control flag
        self._stop_event = threading.Event()
        
        # Setup graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        print("\n✅ Robot car initialized successfully!")
        print("=" * 60)
        
        # Welcome beep
        self.buzzer.beep(0.1)
        
        if self.lcd:
            self.lcd.display_message("Robot Car", "Ready!")
            time.sleep(1)
    
    def _signal_handler(self, sig, frame):
        """Handle shutdown signals gracefully"""
        print("\n\n⚠️  Shutdown signal received")
        self.cleanup()
        sys.exit(0)
    
    # ===== MOVEMENT METHODS =====
    
    def forward(self, duration: Optional[float] = None, speed: int = None):
        """Move forward with optional speed and duration"""
        if speed is not None:
            self.motors.set_speed(speed)
        
        print(f"⬆️  Moving forward (speed: {self.motors.speed}%)")
        if self.lcd:
            self.lcd.display_message("Moving", "Forward >>")
        
        self.motors.forward(None)
        if duration is not None:
            if self._stop_event.wait(duration):
                return
            self.stop()
    
    def backward(self, duration: Optional[float] = None, speed: int = None):
        """Move backward with optional speed and duration"""
        if speed is not None:
            self.motors.set_speed(speed)
        
        print(f"⬇️  Moving backward (speed: {self.motors.speed}%)")
        if self.lcd:
            self.lcd.display_message("Moving", "<< Backward")
        
        self.motors.backward(None)
        if duration is not None:
            if self._stop_event.wait(duration):
                return
            self.stop()
    
    def turn_left(self, duration: Optional[float] = None, speed: int = None):
        """Turn left with optional speed and duration"""
        if speed is not None:
            self.motors.set_speed(speed)
        
        print(f"⬅️  Turning left (speed: {self.motors.speed}%)")
        if self.lcd:
            self.lcd.display_message("Turning", "<< Left")
        
        self.motors.turn_left(None)
        if duration is not None:
            if self._stop_event.wait(duration):
                return
            self.stop()
    
    def turn_right(self, duration: Optional[float] = None, speed: int = None):
        """Turn right with optional speed and duration"""
        if speed is not None:
            self.motors.set_speed(speed)
        
        print(f"➡️  Turning right (speed: {self.motors.speed}%)")
        if self.lcd:
            self.lcd.display_message("Turning", "Right >>")
        
        self.motors.turn_right(None)
        if duration is not None:
            if self._stop_event.wait(duration):
                return
            self.stop()
    
    def stop(self):
        """Stop all movement"""
        print("🛑 Stopping")
        if self.lcd:
            self.lcd.display_message("Status", "Stopped")
        
        self.motors.stop()
    
    def set_speed(self, speed: int):
        """Set motor speed (0-100%)"""
        self.motors.set_speed(speed)
        print(f"⚡ Speed set to {speed}%")
        if self.lcd:
            self.lcd.display_message("Speed Set", f"{speed}%")
            self._stop_event.wait(0.5)
    
    # ===== SENSOR METHODS =====
    
    def get_distance(self) -> Optional[float]:
        """Get distance from ultrasonic sensor"""
        return self.ultrasonic.get_distance()
    
    def get_temperature_humidity(self) -> tuple:
        """Get temperature and humidity from DHT11"""
        if self.dht:
            return self.dht.read()
        return (None, None)
    
    # ===== AUTONOMOUS BEHAVIORS =====
    
    def obstacle_avoidance(self, duration: Optional[float] = None, 
                          threshold_cm: float = 20, speed: int = 40):
        """
        Autonomous obstacle avoidance mode
        
        Args:
            duration: How long to run (None = indefinitely)
            threshold_cm: Distance threshold for obstacles
            speed: Movement speed (0-100%)
        """
        print(f"\n🚦 Starting Obstacle Avoidance Mode")
        print(f"   Threshold: {threshold_cm}cm | Speed: {speed}%")
        print("   Press Ctrl+C to stop\n")
        
        self.set_speed(speed)
        
        if self.lcd:
            self.lcd.display_message("Obstacle Avoid", f"Threshold:{threshold_cm}cm")
            time.sleep(1)
        
        self._stop_event.clear()
        start_time = time.time()
        
        try:
            while True:
                if self._stop_event.is_set():
                    break
                
                # Check duration
                if duration and (time.time() - start_time) >= duration:
                    break
                
                # Measure distance
                distance = self.get_distance()
                
                if distance is None:
                    if self._stop_event.wait(0.1):
                        break
                    continue
                
                print(f"📏 Distance: {distance:.1f} cm", end="\r")
                
                if self.lcd:
                    self.lcd.write(f"Dist: {distance:.1f}cm", 2)
                
                # Check for obstacle
                if distance < threshold_cm:
                    print(f"\n⚠️  Obstacle at {distance:.1f}cm!")
                    
                    # Alert
                    self.buzzer.beep(0.05)
                    self.stop()
                    if self._stop_event.wait(0.2):
                        break
                    
                    # Back up
                    print("  ⬇️  Backing up...")
                    self.backward(0.5)
                    if self._stop_event.wait(0.2):
                        break
                    
                    # Randomly choose turn direction
                    import random
                    if random.random() > 0.5:
                        print("  ⬅️  Turning left...")
                        self.turn_left(0.5)
                    else:
                        print("  ➡️  Turning right...")
                        self.turn_right(0.5)
                    
                    if self._stop_event.wait(0.2):
                        break
                else:
                    # Path clear - move forward
                    self.motors.forward()
                
                if self._stop_event.wait(0.1):
                    break
                
        except KeyboardInterrupt:
            print("\n\n🛑 Obstacle avoidance stopped")
        finally:
            self.stop()
    
    def patrol_mode(self, duration: float = 30):
        """
        Patrol in a pattern (forward, turn, repeat)
        
        Args:
            duration: Total patrol duration in seconds
        """
        print(f"\n👮 Starting Patrol Mode ({duration}s)")
        print("   Press Ctrl+C to stop\n")
        
        if self.lcd:
            self.lcd.display_message("Patrol Mode", "Active")
        
        self.set_speed(50)
        self._stop_event.clear()
        start_time = time.time()
        
        try:
            while (time.time() - start_time) < duration:
                if self._stop_event.is_set():
                    break
                
                # Forward
                print("⬆️  Patrolling forward...")
                self.forward(2)
                if self._stop_event.wait(0.5):
                    break
                
                # Turn
                print("➡️  Turning...")
                self.turn_right(0.5)
                if self._stop_event.wait(0.5):
                    break
                
        except KeyboardInterrupt:
            print("\n🛑 Patrol stopped")
        finally:
            self.stop()
    
    # ===== CAMERA METHODS =====
    
    def capture_photo(self, filename: str = "capture.jpg"):
        """Capture photo with camera"""
        if not self.camera:
            print("⚠️  Camera not enabled")
            return None
        
        print(f"📸 Capturing photo: {filename}")
        frame = self.camera.capture_frame()
        
        if frame is not None:
            self.camera.save_image(frame, filename)
            print(f"✅ Photo saved: {filename}")
            
            if self.lcd:
                self.lcd.display_message("Photo Captured", filename[:16])
                self._stop_event.wait(1)
        
        return frame
    
    def face_detection_mode(self, duration: float = 30):
        """
        Face detection mode with camera
        
        Args:
            duration: How long to run face detection
        """
        if not self.camera:
            print("⚠️  Camera not enabled")
            return
        
        print(f"\n👤 Starting Face Detection Mode ({duration}s)")
        print("   Press Ctrl+C to stop\n")
        
        if self.lcd:
            self.lcd.display_message("Face Detection", "Active")
        
        import cv2
        start_time = time.time()
        
        try:
            while (time.time() - start_time) < duration:
                if self._stop_event.is_set():
                    break
                    
                frame = self.camera.capture_frame()
                if frame is None:
                    continue
                
                faces = self.camera.detect_faces(frame)
                
                if len(faces) > 0:
                    print(f"👤 {len(faces)} face(s) detected!")
                    self.buzzer.beep(0.05)
                    
                    if self.lcd:
                        self.lcd.display_message("Faces Detected", f"Count: {len(faces)}")
                    
                    # Save image with faces
                    frame_with_faces = self.camera.draw_faces(frame, faces)
                    self.camera.save_image(frame_with_faces, 
                                          f"face_{int(time.time())}.jpg")
                else:
                    print("No faces detected", end="\r")
                
                self._stop_event.wait(0.5)
                
        except KeyboardInterrupt:
            print("\n🛑 Face detection stopped")
    
    # ===== STATUS & MONITORING =====
    
    def display_status(self):
        """Display robot status on console and LCD"""
        print("\n" + "=" * 60)
        print("  📊 ROBOT STATUS")
        print("=" * 60)
        
        # Distance
        distance = self.get_distance()
        if distance:
            print(f"📏 Distance: {distance:.1f} cm")
        
        # Temperature & Humidity
        if self.dht:
            temp, humidity = self.get_temperature_humidity()
            if temp is not None:
                print(f"🌡️  Temperature: {temp}°C")
                print(f"💧 Humidity: {humidity}%")
                
                if self.lcd:
                    self.lcd.display_message(f"T:{temp}C H:{humidity}%", 
                                            f"D:{distance:.1f}cm" if distance else "")
        
        # Speed
        print(f"⚡ Current Speed: {self.motors.speed}%")
        
        print("=" * 60 + "\n")
    
    def monitor_sensors(self, duration: float = 30):
        """
        Continuously monitor and display sensor readings
        
        Args:
            duration: Monitoring duration in seconds
        """
        print(f"\n📡 Monitoring Sensors ({duration}s)")
        print("   Press Ctrl+C to stop\n")
        
        start_time = time.time()
        
        try:
            while (time.time() - start_time) < duration:
                if self._stop_event.is_set():
                    break
                    
                distance = self.get_distance()
                
                status_line = f"📏 {distance:.1f}cm" if distance else "📏 --"
                
                if self.dht:
                    temp, humidity = self.get_temperature_humidity()
                    if temp is not None:
                        status_line += f" | 🌡️ {temp}°C | 💧 {humidity}%"
                        
                        if self.lcd:
                            self.lcd.display_message(f"T:{temp}C H:{humidity}%",
                                                    f"Dist: {distance:.1f}cm" if distance else "")
                
                print(status_line, end="\r")
                self._stop_event.wait(1)
                
        except KeyboardInterrupt:
            print("\n🛑 Monitoring stopped")
    
    # ===== CLEANUP =====
    
    def cleanup(self):
        """Clean up all resources"""
        print("\n🧹 Cleaning up resources...")
        
        self.stop()
        
        # Cleanup components
        self.motors.cleanup()
        self.ultrasonic.cleanup()
        self.buzzer.cleanup()
        
        if self.camera:
            self.camera.cleanup()
        
        if self.lcd:
            self.lcd.cleanup()
        
        if self.dht:
            self.dht.cleanup()
        
        if self.voice_controller:
            try:
                self.voice_controller.stop()
            except Exception as e:
                print(f"⚠️ Error stopping voice controller: {e}")
        
        GPIO.cleanup()
        
        print("✅ Cleanup complete!")


# ===== EXAMPLE USAGE AND TESTS =====

def test_basic_movement(robot: RobotCar):
    """Test basic movement functions"""
    print("\n🧪 Testing Basic Movement\n")
    
    robot.set_speed(30)
    
    print("Forward 2 seconds...")
    robot.forward(duration=2)
    time.sleep(0.5)
    
    print("Backward 2 seconds...")
    robot.backward(duration=2)
    time.sleep(0.5)
    
    print("Turn left 1 second...")
    robot.turn_left(duration=1)
    time.sleep(0.5)
    
    print("Turn right 1 second...")
    robot.turn_right(duration=1)
    time.sleep(0.5)
    
    print("✅ Movement test complete!\n")


def test_sensors(robot: RobotCar):
    """Test sensor readings"""
    print("\n🧪 Testing Sensors\n")
    
    # Test ultrasonic
    print("Testing ultrasonic sensor (5 readings)...")
    for i in range(5):
        distance = robot.get_distance()
        if distance:
            print(f"  Reading {i+1}: {distance:.1f} cm")
        time.sleep(0.5)
    
    # Test DHT11
    if robot.dht:
        print("\nTesting DHT11 sensor (3 readings)...")
        for i in range(3):
            temp, humidity = robot.get_temperature_humidity()
            if temp is not None:
                print(f"  Reading {i+1}: {temp}°C, {humidity}% RH")
            time.sleep(2)
    
    # Test buzzer
    print("\nTesting buzzer...")
    robot.buzzer.alarm(3)
    
    print("\n✅ Sensor test complete!\n")


def main_menu(robot: RobotCar):
    """Interactive menu for robot control"""
    while True:
        print("\n" + "=" * 60)
        print("  🤖 ROBOT CAR CONTROL MENU")
        print("=" * 60)
        print("  1. Test Basic Movement")
        print("  2. Test Sensors")
        print("  3. Obstacle Avoidance Mode")
        print("  4. Patrol Mode")
        print("  5. Monitor Sensors")
        print("  6. Display Status")
        print("  7. Capture Photo")
        print("  8. Face Detection Mode")
        print("  9. Set Speed")
        print("  0. Exit")
        print("=" * 60)
        
        choice = input("\nEnter choice (0-9): ").strip()
        
        if choice == '1':
            test_basic_movement(robot)
        elif choice == '2':
            test_sensors(robot)
        elif choice == '3':
            duration = input("Duration (seconds, or Enter for continuous): ").strip()
            duration = float(duration) if duration else None
            robot.obstacle_avoidance(duration=duration)
        elif choice == '4':
            duration = input("Duration (seconds, default 30): ").strip()
            duration = float(duration) if duration else 30
            robot.patrol_mode(duration=duration)
        elif choice == '5':
            duration = input("Duration (seconds, default 30): ").strip()
            duration = float(duration) if duration else 30
            robot.monitor_sensors(duration=duration)
        elif choice == '6':
            robot.display_status()
        elif choice == '7':
            filename = input("Filename (default capture.jpg): ").strip()
            filename = filename if filename else "capture.jpg"
            robot.capture_photo(filename)
        elif choice == '8':
            duration = input("Duration (seconds, default 30): ").strip()
            duration = float(duration) if duration else 30
            robot.face_detection_mode(duration=duration)
        elif choice == '9':
            speed = input("Speed (0-100%): ").strip()
            if speed.isdigit():
                robot.set_speed(int(speed))
        elif choice == '0':
            print("\n👋 Exiting...")
            break
        else:
            print("❌ Invalid choice!")


def main():
    """Main program entry point"""
    robot = None
    
    try:
        # Initialize robot with optional components
        print("\n🔧 Component Configuration")
        enable_camera = input("Enable camera? (y/n, default n): ").lower() == 'y'
        enable_lcd = input("Enable LCD display? (y/n, default n): ").lower() == 'y'
        enable_dht = input("Enable DHT11 sensor? (y/n, default n): ").lower() == 'y'
        enable_voice = input("Enable voice control? (y/n, default n): ").lower() == 'y'
        
        robot = RobotCar(
            enable_camera=enable_camera,
            enable_lcd=enable_lcd,
            enable_dht=enable_dht,
            enable_voice=enable_voice
        )
        
        time.sleep(1)
        
        # Run interactive menu
        main_menu(robot)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if robot:
            robot.cleanup()
        print("\n👋 Goodbye!\n")


if __name__ == "__main__":
    main()
