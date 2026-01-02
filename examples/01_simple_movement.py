#!/usr/bin/env python3
"""
Simple Example - Basic Robot Movement
Demonstrates basic movement using the OOP robot car
"""

from robot_car_oop import RobotCar
import time

def main():
    print("=" * 60)
    print("  Simple Movement Example")
    print("=" * 60)
    
    # Initialize robot (no optional components)
    robot = RobotCar(enable_camera=False, enable_lcd=False, enable_dht=False)
    
    try:
        # Set speed to 40%
        robot.set_speed(40)
        time.sleep(1)
        
        # Move in a square pattern
        print("\n🔲 Moving in square pattern...\n")
        
        for i in range(4):
            print(f"Side {i+1}:")
            robot.forward(duration=2)
            time.sleep(0.5)
            robot.turn_right(duration=0.75)
            time.sleep(0.5)
        
        print("\n✅ Square complete!")
        
        # Move in a circle (continuous turn while moving)
        print("\n🔵 Moving in circle pattern...\n")
        robot.set_speed(30)
        robot.motors.set_speed(30)
        
        # One motor slower creates circle
        robot.motors.pwm_left.ChangeDutyCycle(30)
        robot.motors.pwm_right.ChangeDutyCycle(50)
        robot.motors.forward(duration=5)
        
        robot.stop()
        print("\n✅ Circle complete!")
        
    finally:
        robot.cleanup()
        print("\n👋 Done!\n")

if __name__ == "__main__":
    main()
