#!/usr/bin/env python3
"""
Ultrasonic Sensor Test Script
Tests the HC-SR04 ultrasonic distance sensor
"""

import RPi.GPIO as GPIO
import time
import sys
from components.ultrasonic_sensor import UltrasonicSensor


def test_basic_distance():
    """Test basic distance measurement"""
    print("\n" + "="*50)
    print("TEST 1: Basic Distance Measurement")
    print("="*50)
    
    sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
    
    print("\nMeasuring distance 10 times...")
    print("Move your hand closer/farther to see changes\n")
    
    for i in range(10):
        distance = sensor.get_distance()
        if distance is not None:
            print(f"  Measurement {i+1}: {distance:.2f} cm")
        else:
            print(f"  Measurement {i+1}: Failed to read")
        time.sleep(0.5)
    
    sensor.cleanup()
    print("\n✓ Basic distance test completed")


def test_continuous_monitoring():
    """Test continuous distance monitoring"""
    print("\n" + "="*50)
    print("TEST 2: Continuous Distance Monitoring")
    print("="*50)
    print("Press Ctrl+C to stop\n")
    
    sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
    
    try:
        while True:
            distance = sensor.get_distance()
            if distance is not None:
                # Create visual bar representation
                bar_length = int(distance / 5)
                bar = "█" * min(bar_length, 50)
                print(f"\rDistance: {distance:6.2f} cm |{bar:<50}|", end="", flush=True)
            else:
                print(f"\rDistance: ---.-- cm |{' '*50}|", end="", flush=True)
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\n✓ Continuous monitoring stopped")
    finally:
        sensor.cleanup()


def test_obstacle_detection():
    """Test obstacle detection with threshold"""
    print("\n" + "="*50)
    print("TEST 3: Obstacle Detection")
    print("="*50)
    
    sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
    threshold = 20  # cm
    
    print(f"\nDetecting obstacles within {threshold} cm")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            distance = sensor.get_distance()
            if distance is not None:
                is_obstacle = distance < threshold
                status = "⚠️  OBSTACLE DETECTED!" if is_obstacle else "✓ Clear"
                print(f"\rDistance: {distance:6.2f} cm - {status}    ", end="", flush=True)
            else:
                print(f"\rDistance: ---.-- cm - Measuring...    ", end="", flush=True)
            time.sleep(0.2)
            
    except KeyboardInterrupt:
        print("\n\n✓ Obstacle detection test stopped")
    finally:
        sensor.cleanup()


def test_range_detection():
    """Test different distance ranges"""
    print("\n" + "="*50)
    print("TEST 4: Range Detection")
    print("="*50)
    
    sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
    
    ranges = [
        (0, 10, "Very Close", "🔴"),
        (10, 30, "Close", "🟠"),
        (30, 60, "Medium", "🟡"),
        (60, 100, "Far", "🟢"),
        (100, 400, "Very Far", "🔵")
    ]
    
    print("\nDistance range classification:")
    print("Press Ctrl+C to stop\n")
    
    try:
        while True:
            distance = sensor.get_distance()
            if distance is not None:
                range_name = "Out of Range"
                indicator = "⚪"
                
                for min_dist, max_dist, name, emoji in ranges:
                    if min_dist <= distance < max_dist:
                        range_name = name
                        indicator = emoji
                        break
                
                print(f"\r{indicator} Distance: {distance:6.2f} cm - {range_name:<12}", end="", flush=True)
            else:
                print(f"\r⚪ Distance: ---.-- cm - Measuring...    ", end="", flush=True)
            time.sleep(0.2)
            
    except KeyboardInterrupt:
        print("\n\n✓ Range detection test stopped")
    finally:
        sensor.cleanup()


def main():
    """Main test function"""
    print("\n" + "="*50)
    print("ULTRASONIC SENSOR TEST SUITE")
    print("="*50)
    print("\nHC-SR04 Ultrasonic Distance Sensor")
    print("Pins: Trigger=GPIO17, Echo=GPIO18")
    
    # Setup GPIO mode
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    
    tests = [
        ("1", "Basic Distance Measurement", test_basic_distance),
        ("2", "Continuous Distance Monitoring", test_continuous_monitoring),
        ("3", "Obstacle Detection", test_obstacle_detection),
        ("4", "Range Detection", test_range_detection),
        ("5", "Run All Tests", None)
    ]
    
    print("\nAvailable Tests:")
    for key, name, _ in tests:
        print(f"  {key}. {name}")
    print("  q. Quit")
    
    try:
        while True:
            choice = input("\nSelect test (1-5, q): ").strip().lower()
            
            if choice == 'q':
                break
            elif choice == '1':
                test_basic_distance()
            elif choice == '2':
                test_continuous_monitoring()
            elif choice == '3':
                test_obstacle_detection()
            elif choice == '4':
                test_range_detection()
            elif choice == '5':
                test_basic_distance()
                test_continuous_monitoring()
                test_obstacle_detection()
                test_range_detection()
            else:
                print("Invalid choice. Please try again.")
    
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    finally:
        GPIO.cleanup()
        print("\n✓ GPIO cleanup completed")
        print("="*50)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        GPIO.cleanup()
        sys.exit(1)
