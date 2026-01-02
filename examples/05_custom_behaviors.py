#!/usr/bin/env python3
"""
Custom Behavior Example
Demonstrates creating custom robot behaviors
"""

from robot_car_oop import RobotCar
import time
import random

def dance_routine(robot: RobotCar):
    """Make the robot do a dance routine"""
    print("\n💃 Starting dance routine!\n")
    
    robot.set_speed(60)
    robot.buzzer.beep_pattern([(0.1, 0.1), (0.1, 0.1), (0.2, 0.2)])
    
    moves = [
        ("Spin right", lambda: robot.turn_right(0.5)),
        ("Spin left", lambda: robot.turn_left(0.5)),
        ("Forward shimmy", lambda: robot.forward(0.3)),
        ("Backward shimmy", lambda: robot.backward(0.3)),
    ]
    
    for i in range(8):
        move_name, move_func = random.choice(moves)
        print(f"  {i+1}. {move_name}")
        move_func()
        robot.buzzer.beep(0.05)
        time.sleep(0.2)
    
    robot.stop()
    robot.buzzer.beep_pattern([(0.1, 0.1), (0.1, 0.1)])
    print("\n✅ Dance complete!\n")


def follow_the_wall(robot: RobotCar, duration: float = 30):
    """
    Wall-following behavior
    Keeps robot moving while maintaining distance from wall on right side
    """
    print(f"\n🧱 Following wall for {duration} seconds...\n")
    
    robot.set_speed(35)
    target_distance = 20  # cm from wall
    
    start_time = time.time()
    
    try:
        while (time.time() - start_time) < duration:
            distance = robot.get_distance()
            
            if distance is None:
                robot.forward()
                continue
            
            print(f"Distance to wall: {distance:.1f} cm", end="\r")
            
            if distance < target_distance - 5:
                # Too close - turn left
                robot.turn_left(0.2)
            elif distance > target_distance + 5:
                # Too far - turn right
                robot.turn_right(0.2)
            else:
                # Good distance - go forward
                robot.forward()
            
            time.sleep(0.1)
    
    except KeyboardInterrupt:
        print("\n⚠️  Stopped by user")
    
    finally:
        robot.stop()
    
    print("\n✅ Wall following complete!\n")


def search_and_beep(robot: RobotCar):
    """
    Search for objects by scanning area
    Beep when object detected within range
    """
    print("\n🔍 Searching for objects...\n")
    
    robot.set_speed(0)  # Stationary scanning
    
    # Scan 180 degrees
    print("Scanning area...")
    
    for angle in range(0, 180, 15):
        robot.turn_right(0.1)
        time.sleep(0.2)
        
        distance = robot.get_distance()
        if distance and distance < 30:
            print(f"  📍 Object detected at {angle}° - {distance:.1f} cm")
            robot.buzzer.beep(0.1)
            time.sleep(0.3)
        
    print("\n✅ Scan complete!\n")
    robot.stop()


def main():
    print("=" * 60)
    print("  Custom Behaviors Example")
    print("=" * 60)
    
    robot = RobotCar(enable_camera=False, enable_lcd=True, enable_dht=False)
    
    try:
        print("\nAvailable behaviors:")
        print("1. Dance Routine")
        print("2. Follow the Wall")
        print("3. Search and Beep")
        print("4. All Behaviors")
        
        choice = input("\nSelect behavior (1-4): ").strip()
        
        if choice == '1':
            dance_routine(robot)
        elif choice == '2':
            duration = float(input("Duration (seconds, default 30): ") or "30")
            follow_the_wall(robot, duration)
        elif choice == '3':
            search_and_beep(robot)
        elif choice == '4':
            dance_routine(robot)
            time.sleep(2)
            search_and_beep(robot)
            time.sleep(2)
            follow_the_wall(robot, 20)
        else:
            print("Invalid choice!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
    
    finally:
        robot.cleanup()
        print("\n👋 Done!\n")


if __name__ == "__main__":
    main()
