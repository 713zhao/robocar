#!/usr/bin/env python3
"""Diagnostic Ultrasonic Sensor Test"""

import RPi.GPIO as GPIO
import time

# Setup
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

TRIGGER = 20
ECHO = 21

GPIO.setup(TRIGGER, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)
GPIO.output(TRIGGER, GPIO.LOW)

print("\n" + "="*60)
print("ULTRASONIC SENSOR DIAGNOSTIC TEST")
print("="*60)
print(f"Trigger Pin: GPIO{TRIGGER}")
print(f"Echo Pin: GPIO{ECHO}\n")

time.sleep(0.5)

print("Taking 10 measurements...\n")

for i in range(10):
    try:
        # Send trigger pulse
        GPIO.output(TRIGGER, GPIO.HIGH)
        time.sleep(0.00001)
        GPIO.output(TRIGGER, GPIO.LOW)
        
        # Wait for echo start
        timeout_start = time.time() + 1.0
        while GPIO.input(ECHO) == 0:
            pulse_start = time.time()
            if time.time() > timeout_start:
                print(f"{i+1}. TIMEOUT - No echo start")
                break
        else:
            # Wait for echo end
            timeout_end = time.time() + 1.0
            while GPIO.input(ECHO) == 1:
                pulse_end = time.time()
                if time.time() > timeout_end:
                    print(f"{i+1}. TIMEOUT - No echo end")
                    break
            else:
                # Calculate distance
                duration = pulse_end - pulse_start
                distance = duration * 17150
                distance = round(distance, 2)
                
                if 2 <= distance <= 400:
                    bar = "█" * min(int(distance / 5), 40)
                    print(f"{i+1}. {distance:7.2f} cm |{bar}")
                else:
                    print(f"{i+1}. {distance:7.2f} cm [OUT OF RANGE]")
        
        time.sleep(0.5)
        
    except Exception as e:
        print(f"{i+1}. ERROR: {e}")

GPIO.cleanup()
print("\n" + "="*60 + "\n")
