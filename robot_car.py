#!/usr/bin/env python3
"""
Raspberry Pi 4 Robot Car - Main Control Module
Created: January 2, 2026
Compatible with: Pi 4, Pi OS Lite (Debian Trixie)

This module provides a comprehensive class for controlling a robot car
with various sensors and actuators.
"""

import RPi.GPIO as GPIO
import time
from typing import Optional, Tuple
import threading

class RobotCar:
    """Main robot car control class"""
    
    def __init__(self):
        """Initialize the robot car with default GPIO configuration"""
        print("🤖 Initializing Robot Car...")
        
        # Setup GPIO mode
        GPIO.setmode(GPIO.BCM)  # Use Broadcom pin numbering
        GPIO.setwarnings(False)
        
        # Motor pins (adjust based on your motor driver)
        # Using L298N or similar H-bridge motor driver
        self.MOTOR_LEFT_FORWARD = 23
        self.MOTOR_LEFT_BACKWARD = 24
        self.MOTOR_RIGHT_FORWARD = 27
        self.MOTOR_RIGHT_BACKWARD = 22
        self.MOTOR_LEFT_ENABLE = 25   # PWM for speed control
        self.MOTOR_RIGHT_ENABLE = 12  # PWM for speed control
        
        # Ultrasonic sensor pins (HC-SR04)
        self.ULTRASONIC_TRIGGER = 17
        self.ULTRASONIC_ECHO = 18
        
        # Buzzer pin
        self.BUZZER_PIN = 26
        
        # Default speed (0-100)
        self.speed = 50
        
        # Initialize components
        self._setup_motors()
        self._setup_ultrasonic()
        self._setup_buzzer()
        
        print("✅ Robot Car initialized successfully!")
    
    def _setup_motors(self):
        """Configure motor GPIO pins"""
        print("  Setting up motors...")
        
        # Set motor direction pins as outputs
        motor_pins = [
            self.MOTOR_LEFT_FORWARD,
            self.MOTOR_LEFT_BACKWARD,
            self.MOTOR_RIGHT_FORWARD,
            self.MOTOR_RIGHT_BACKWARD,
            self.MOTOR_LEFT_ENABLE,
            self.MOTOR_RIGHT_ENABLE
        ]
        
        for pin in motor_pins:
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)
        
        # Setup PWM for speed control (1000 Hz frequency)
        self.pwm_left = GPIO.PWM(self.MOTOR_LEFT_ENABLE, 1000)
        self.pwm_right = GPIO.PWM(self.MOTOR_RIGHT_ENABLE, 1000)
        
        # Start PWM with 0% duty cycle (stopped)
        self.pwm_left.start(0)
        self.pwm_right.start(0)
        
        print("    ✓ Motors configured")
    
    def _setup_ultrasonic(self):
        """Configure ultrasonic sensor"""
        print("  Setting up ultrasonic sensor...")
        GPIO.setup(self.ULTRASONIC_TRIGGER, GPIO.OUT)
        GPIO.setup(self.ULTRASONIC_ECHO, GPIO.IN)
        GPIO.output(self.ULTRASONIC_TRIGGER, GPIO.LOW)
        print("    ✓ Ultrasonic sensor configured")
    
    def _setup_buzzer(self):
        """Configure buzzer"""
        print("  Setting up buzzer...")
        GPIO.setup(self.BUZZER_PIN, GPIO.OUT)
        GPIO.output(self.BUZZER_PIN, GPIO.LOW)
        print("    ✓ Buzzer configured")
    
    def set_speed(self, speed: int):
        """
        Set motor speed (0-100)
        
        Args:
            speed: Speed percentage (0-100)
        """
        self.speed = max(0, min(100, speed))  # Clamp between 0-100
        print(f"⚡ Speed set to {self.speed}%")
    
    def forward(self, duration: Optional[float] = None):
        """
        Move forward
        
        Args:
            duration: Optional duration in seconds. If None, moves indefinitely.
        """
        print(f"⬆️  Moving forward (speed: {self.speed}%)")
        
        # Left motor forward
        GPIO.output(self.MOTOR_LEFT_FORWARD, GPIO.HIGH)
        GPIO.output(self.MOTOR_LEFT_BACKWARD, GPIO.LOW)
        
        # Right motor forward
        GPIO.output(self.MOTOR_RIGHT_FORWARD, GPIO.HIGH)
        GPIO.output(self.MOTOR_RIGHT_BACKWARD, GPIO.LOW)
        
        # Set speed
        self.pwm_left.ChangeDutyCycle(self.speed)
        self.pwm_right.ChangeDutyCycle(self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def backward(self, duration: Optional[float] = None):
        """
        Move backward
        
        Args:
            duration: Optional duration in seconds. If None, moves indefinitely.
        """
        print(f"⬇️  Moving backward (speed: {self.speed}%)")
        
        # Left motor backward
        GPIO.output(self.MOTOR_LEFT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_LEFT_BACKWARD, GPIO.HIGH)
        
        # Right motor backward
        GPIO.output(self.MOTOR_RIGHT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_RIGHT_BACKWARD, GPIO.HIGH)
        
        # Set speed
        self.pwm_left.ChangeDutyCycle(self.speed)
        self.pwm_right.ChangeDutyCycle(self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def turn_left(self, duration: Optional[float] = None):
        """
        Turn left (left motor backward, right motor forward)
        
        Args:
            duration: Optional duration in seconds. If None, turns indefinitely.
        """
        print(f"⬅️  Turning left (speed: {self.speed}%)")
        
        # Left motor backward
        GPIO.output(self.MOTOR_LEFT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_LEFT_BACKWARD, GPIO.HIGH)
        
        # Right motor forward
        GPIO.output(self.MOTOR_RIGHT_FORWARD, GPIO.HIGH)
        GPIO.output(self.MOTOR_RIGHT_BACKWARD, GPIO.LOW)
        
        # Set speed
        self.pwm_left.ChangeDutyCycle(self.speed)
        self.pwm_right.ChangeDutyCycle(self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def turn_right(self, duration: Optional[float] = None):
        """
        Turn right (left motor forward, right motor backward)
        
        Args:
            duration: Optional duration in seconds. If None, turns indefinitely.
        """
        print(f"➡️  Turning right (speed: {self.speed}%)")
        
        # Left motor forward
        GPIO.output(self.MOTOR_LEFT_FORWARD, GPIO.HIGH)
        GPIO.output(self.MOTOR_LEFT_BACKWARD, GPIO.LOW)
        
        # Right motor backward
        GPIO.output(self.MOTOR_RIGHT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_RIGHT_BACKWARD, GPIO.HIGH)
        
        # Set speed
        self.pwm_left.ChangeDutyCycle(self.speed)
        self.pwm_right.ChangeDutyCycle(self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def stop(self):
        """Stop all motors"""
        print("🛑 Stopping")
        
        # Stop both motors
        GPIO.output(self.MOTOR_LEFT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_LEFT_BACKWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_RIGHT_FORWARD, GPIO.LOW)
        GPIO.output(self.MOTOR_RIGHT_BACKWARD, GPIO.LOW)
        
        # Set PWM to 0
        self.pwm_left.ChangeDutyCycle(0)
        self.pwm_right.ChangeDutyCycle(0)
    
    def get_distance(self) -> Optional[float]:
        """
        Measure distance using HC-SR04 ultrasonic sensor
        
        Returns:
            Distance in centimeters, or None if measurement fails
        """
        try:
            # Send trigger pulse
            GPIO.output(self.ULTRASONIC_TRIGGER, GPIO.HIGH)
            time.sleep(0.00001)  # 10 microseconds
            GPIO.output(self.ULTRASONIC_TRIGGER, GPIO.LOW)
            
            # Wait for echo start
            timeout = time.time() + 0.1  # 100ms timeout
            while GPIO.input(self.ULTRASONIC_ECHO) == 0:
                pulse_start = time.time()
                if pulse_start > timeout:
                    return None
            
            # Wait for echo end
            timeout = time.time() + 0.1
            while GPIO.input(self.ULTRASONIC_ECHO) == 1:
                pulse_end = time.time()
                if pulse_end > timeout:
                    return None
            
            # Calculate distance
            pulse_duration = pulse_end - pulse_start
            distance = pulse_duration * 17150  # Speed of sound / 2
            distance = round(distance, 2)
            
            return distance if 2 <= distance <= 400 else None
            
        except Exception as e:
            print(f"❌ Ultrasonic sensor error: {e}")
            return None
    
    def beep(self, duration: float = 0.1):
        """
        Sound buzzer
        
        Args:
            duration: Beep duration in seconds
        """
        GPIO.output(self.BUZZER_PIN, GPIO.HIGH)
        time.sleep(duration)
        GPIO.output(self.BUZZER_PIN, GPIO.LOW)
    
    def obstacle_avoidance_mode(self, threshold_cm: float = 20, duration: Optional[float] = None):
        """
        Autonomous obstacle avoidance mode
        
        Args:
            threshold_cm: Distance threshold for obstacle detection (cm)
            duration: Optional duration to run. If None, runs until interrupted.
        """
        print(f"🚦 Starting obstacle avoidance mode (threshold: {threshold_cm}cm)")
        print("   Press Ctrl+C to stop")
        
        start_time = time.time()
        
        try:
            while True:
                # Check duration
                if duration and (time.time() - start_time) >= duration:
                    break
                
                distance = self.get_distance()
                
                if distance is None:
                    continue
                
                print(f"📏 Distance: {distance:.1f} cm", end="\r")
                
                if distance < threshold_cm:
                    print(f"\n⚠️  Obstacle detected at {distance:.1f}cm!")
                    self.beep(0.05)
                    self.stop()
                    time.sleep(0.2)
                    
                    # Back up
                    print("  ⬇️  Backing up...")
                    self.backward(0.5)
                    time.sleep(0.2)
                    
                    # Turn randomly left or right
                    import random
                    if random.random() > 0.5:
                        print("  ⬅️  Turning left...")
                        self.turn_left(0.5)
                    else:
                        print("  ➡️  Turning right...")
                        self.turn_right(0.5)
                    
                    time.sleep(0.2)
                else:
                    # Move forward
                    self.forward()
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Obstacle avoidance stopped by user")
        finally:
            self.stop()
    
    def cleanup(self):
        """Clean up GPIO resources"""
        print("\n🧹 Cleaning up GPIO...")
        self.stop()
        self.pwm_left.stop()
        self.pwm_right.stop()
        GPIO.cleanup()
        print("✅ Cleanup complete!")


# Example usage and test functions
def test_motors(robot: RobotCar):
    """Test all motor movements"""
    print("\n🧪 Testing Motors...\n")
    
    robot.set_speed(30)
    
    print("Testing forward...")
    robot.forward(2)
    time.sleep(0.5)
    
    print("Testing backward...")
    robot.backward(2)
    time.sleep(0.5)
    
    print("Testing left turn...")
    robot.turn_left(1)
    time.sleep(0.5)
    
    print("Testing right turn...")
    robot.turn_right(1)
    time.sleep(0.5)
    
    robot.stop()
    print("✅ Motor test complete!")


def test_ultrasonic(robot: RobotCar):
    """Test ultrasonic sensor"""
    print("\n🧪 Testing Ultrasonic Sensor...\n")
    print("Measuring distance for 10 seconds...")
    print("(Move your hand in front of the sensor)\n")
    
    start_time = time.time()
    while time.time() - start_time < 10:
        distance = robot.get_distance()
        if distance:
            print(f"📏 Distance: {distance:.1f} cm")
        else:
            print("❌ No reading")
        time.sleep(0.5)
    
    print("\n✅ Ultrasonic test complete!")


def test_buzzer(robot: RobotCar):
    """Test buzzer"""
    print("\n🧪 Testing Buzzer...\n")
    
    for i in range(3):
        print(f"Beep {i+1}...")
        robot.beep(0.2)
        time.sleep(0.3)
    
    print("✅ Buzzer test complete!")


def main():
    """Main demonstration program"""
    print("=" * 50)
    print("  🤖 RASPBERRY PI 4 ROBOT CAR")
    print("=" * 50)
    print()
    
    robot = None
    
    try:
        # Initialize robot
        robot = RobotCar()
        time.sleep(1)
        
        # Run tests
        print("\n" + "=" * 50)
        print("  COMPONENT TESTS")
        print("=" * 50)
        
        test_buzzer(robot)
        time.sleep(1)
        
        test_ultrasonic(robot)
        time.sleep(1)
        
        test_motors(robot)
        time.sleep(1)
        
        # Run autonomous mode
        print("\n" + "=" * 50)
        print("  AUTONOMOUS MODE")
        print("=" * 50)
        
        response = input("\nRun obstacle avoidance mode? (y/n): ")
        if response.lower() == 'y':
            robot.set_speed(40)
            robot.obstacle_avoidance_mode(threshold_cm=25)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted by user")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        if robot:
            robot.cleanup()
        print("\n👋 Goodbye!")


if __name__ == "__main__":
    main()
