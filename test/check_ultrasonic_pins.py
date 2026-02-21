#!/usr/bin/env python3
"""Check GPIO pin states for ultrasonic sensor"""

import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

TRIGGER = 20
ECHO = 21

print("\n" + "="*60)
print("GPIO PIN STATE CHECKER - Ultrasonic Sensor")
print("="*60)

# Setup pins
GPIO.setup(TRIGGER, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# Ensure trigger is low
GPIO.output(TRIGGER, GPIO.LOW)
time.sleep(0.5)

print(f"\n1. Initial State Check:")
print(f"   Trigger (GPIO{TRIGGER}): OUTPUT = LOW")
echo_state = GPIO.input(ECHO)
print(f"   Echo (GPIO{ECHO}): INPUT = {'HIGH' if echo_state else 'LOW'}")

if echo_state == 1:
    print("\n   ⚠️  WARNING: Echo pin is HIGH when it should be LOW!")
    print("   This suggests:")
    print("   - Sensor may not be connected properly")
    print("   - Wiring issue (wrong pins or loose connection)")
    print("   - Sensor may be damaged")
else:
    print("\n   ✓ Echo pin is LOW (correct idle state)")

print(f"\n2. Sending Trigger Pulse:")
GPIO.output(TRIGGER, GPIO.HIGH)
print(f"   Trigger set to HIGH")
time.sleep(0.00001)
GPIO.output(TRIGGER, GPIO.LOW)
print(f"   Trigger set to LOW (10μs pulse sent)")

print(f"\n3. Monitoring Echo Pin for 2 seconds:")
print(f"   Watching for echo response...\n")

start_time = time.time()
echo_went_high = False
echo_went_low = False

while (time.time() - start_time) < 2.0:
    current_state = GPIO.input(ECHO)
    
    if current_state == 1 and not echo_went_high:
        echo_went_high = True
        print(f"   [{time.time() - start_time:.3f}s] Echo went HIGH")
    
    if current_state == 0 and echo_went_high and not echo_went_low:
        echo_went_low = True
        print(f"   [{time.time() - start_time:.3f}s] Echo went LOW")
        break
    
    time.sleep(0.0001)

print(f"\n4. Test Results:")
if echo_went_high and echo_went_low:
    print("   ✅ PASS - Echo pin responded correctly")
    print("   Sensor is working!")
elif echo_went_high and not echo_went_low:
    print("   ⚠️  PARTIAL - Echo went HIGH but didn't return LOW")
    print("   Possible issue with sensor or wiring")
elif not echo_went_high:
    print("   ❌ FAIL - Echo pin never went HIGH")
    print("   Sensor is not responding")
    print("\n   Troubleshooting:")
    print("   1. Check VCC connection (should be 5V)")
    print("   2. Check GND connection")
    print("   3. Verify Trigger is connected to GPIO17")
    print("   4. Verify Echo is connected to GPIO18")
    print("   5. Ensure sensor is powered on")

GPIO.cleanup()
print("\n" + "="*60 + "\n")
