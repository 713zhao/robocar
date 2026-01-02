#!/usr/bin/env python3
"""
Obstacle Avoidance Example
Demonstrates autonomous obstacle avoidance
"""

from robot_car_oop import RobotCar

def main():
    print("=" * 60)
    print("  Obstacle Avoidance Example")
    print("=" * 60)
    
    # Initialize robot with LCD for status display
    robot = RobotCar(enable_camera=False, enable_lcd=True, enable_dht=False)
    
    try:
        print("\n🚦 Starting obstacle avoidance...")
        print("Place obstacles in front of the robot")
        print("Press Ctrl+C to stop\n")
        
        # Run obstacle avoidance
        # threshold_cm=25: stop when obstacle within 25cm
        # speed=35: move at 35% speed
        robot.obstacle_avoidance(
            threshold_cm=25,
            speed=35
        )
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
    
    finally:
        robot.cleanup()
        print("\n👋 Done!\n")

if __name__ == "__main__":
    main()
