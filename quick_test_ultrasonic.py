#!/usr/bin/env python3
"""Quick Ultrasonic Sensor Test - Runs automatically"""

import RPi.GPIO as GPIO
import time
from components.ultrasonic_sensor import UltrasonicSensor

# Setup
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

print("\n" + "="*60)
print("ULTRASONIC SENSOR QUICK TEST")
print("="*60)
print("Pins: Trigger=GPIO20, Echo=GPIO21")
print("Testing 20 measurements with visual display...")
print("Move your hand to see distance changes\n")

sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
try:
    for i in range(20):
        distance = sensor.get_distance()
        if distance is not None:
            # Visual bar (1 block = 5cm)
            bar_length = int(distance / 5)
            bar = "█" * min(bar_length, 40)
            print(f"{i+1:2d}. Distance: {distance:6.2f} cm |{bar:<40}|")
        else:
            print(f"{i+1:2d}. Distance: ---.-- cm |{' '*40}| [ERROR]")
        time.sleep(0.3)
    
    print("\n✓ Test completed successfully!")

except KeyboardInterrupt:
    print("\n\n⚠️  Test interrupted by user")

finally:
    sensor.cleanup()
    GPIO.cleanup()
    print("="*60 + "\n")
