#!/usr/bin/env python3
"""
Quick Reference - Common Robot Car Operations
Copy and paste these code snippets for common tasks
"""

# ═══════════════════════════════════════════════════════════════
# BASIC SETUP
# ═══════════════════════════════════════════════════════════════

import RPi.GPIO as GPIO
from robot_car_oop import RobotCar

GPIO.setmode(GPIO.BCM)

# Create robot with all features
robot = RobotCar(enable_camera=True, enable_lcd=True, enable_dht=True)

# Create robot with minimal features (faster startup)
robot = RobotCar(enable_camera=False, enable_lcd=False, enable_dht=False)


# ═══════════════════════════════════════════════════════════════
# BASIC MOVEMENT
# ═══════════════════════════════════════════════════════════════

# Set speed (0-100%)
robot.set_speed(50)

# Move forward for 2 seconds
robot.forward(duration=2)

# Move backward for 2 seconds
robot.backward(duration=2)

# Turn left for 1 second
robot.turn_left(duration=1)

# Turn right for 1 second
robot.turn_right(duration=1)

# Stop immediately
robot.stop()

# Move forward until stopped
robot.forward()
# ... do something ...
robot.stop()


# ═══════════════════════════════════════════════════════════════
# SQUARE PATTERN
# ═══════════════════════════════════════════════════════════════

robot.set_speed(40)
for i in range(4):
    robot.forward(duration=2)
    time.sleep(0.5)
    robot.turn_right(duration=0.75)
    time.sleep(0.5)


# ═══════════════════════════════════════════════════════════════
# SENSOR READING
# ═══════════════════════════════════════════════════════════════

# Get distance in cm
distance = robot.get_distance()
print(f"Distance: {distance} cm")

# Get temperature and humidity
temp, humidity = robot.get_temperature_humidity()
print(f"Temp: {temp}°C, Humidity: {humidity}%")

# Check if obstacle nearby
if distance and distance < 20:
    print("Obstacle detected!")
    robot.stop()


# ═══════════════════════════════════════════════════════════════
# BUZZER PATTERNS
# ═══════════════════════════════════════════════════════════════

# Single beep
robot.buzzer.beep(0.1)

# Alarm (3 beeps)
robot.buzzer.alarm(3)

# Custom pattern
robot.buzzer.beep_pattern([
    (0.1, 0.1),  # short beep, short pause
    (0.2, 0.2),  # long beep, long pause
    (0.1, 0.1),  # short beep, short pause
])


# ═══════════════════════════════════════════════════════════════
# LCD DISPLAY
# ═══════════════════════════════════════════════════════════════

# Display message on both lines
robot.lcd.display_message("Hello", "Robot!")

# Clear and write to specific line
robot.lcd.clear()
robot.lcd.write("Line 1 Text", line=1)
robot.lcd.write("Line 2 Text", line=2)

# Display sensor readings
distance = robot.get_distance()
robot.lcd.display_message(
    f"Distance: {distance:.1f}",
    "Status: OK"
)


# ═══════════════════════════════════════════════════════════════
# AUTONOMOUS OBSTACLE AVOIDANCE
# ═══════════════════════════════════════════════════════════════

# Run for 60 seconds, avoid obstacles within 20cm, speed 40%
robot.obstacle_avoidance(duration=60, threshold_cm=20, speed=40)

# Run indefinitely (Ctrl+C to stop)
robot.obstacle_avoidance(threshold_cm=25, speed=35)


# ═══════════════════════════════════════════════════════════════
# PATROL MODE
# ═══════════════════════════════════════════════════════════════

# Patrol for 30 seconds
robot.patrol_mode(duration=30)


# ═══════════════════════════════════════════════════════════════
# CAMERA OPERATIONS
# ═══════════════════════════════════════════════════════════════

# Capture photo
robot.capture_photo("my_photo.jpg")

# Face detection for 30 seconds
robot.face_detection_mode(duration=30)

# Manual camera control
frame = robot.camera.capture_frame()
faces = robot.camera.detect_faces(frame)
if len(faces) > 0:
    print(f"Found {len(faces)} faces!")
    frame_with_faces = robot.camera.draw_faces(frame, faces)
    robot.camera.save_image(frame_with_faces, "faces.jpg")


# ═══════════════════════════════════════════════════════════════
# SENSOR MONITORING
# ═══════════════════════════════════════════════════════════════

# Monitor sensors for 60 seconds
robot.monitor_sensors(duration=60)

# Display current status
robot.display_status()

# Custom monitoring loop
for i in range(10):
    distance = robot.get_distance()
    temp, humidity = robot.get_temperature_humidity()
    
    print(f"Reading {i+1}:")
    print(f"  Distance: {distance} cm")
    print(f"  Temp: {temp}°C")
    print(f"  Humidity: {humidity}%")
    
    time.sleep(2)


# ═══════════════════════════════════════════════════════════════
# DIRECT COMPONENT ACCESS
# ═══════════════════════════════════════════════════════════════

# Access motors directly
robot.motors.set_speed(75)
robot.motors.forward(2)

# Access ultrasonic sensor
distance = robot.ultrasonic.get_distance()
is_close = robot.ultrasonic.is_obstacle_detected(threshold_cm=15)

# Access buzzer
robot.buzzer.on()
time.sleep(0.5)
robot.buzzer.off()

# Access camera
frame = robot.camera.capture_frame()

# Access LCD
robot.lcd.clear()
robot.lcd.backlight_on()

# Access DHT11
temp, humidity = robot.dht.read()


# ═══════════════════════════════════════════════════════════════
# CUSTOM BEHAVIOR: WALL FOLLOWING
# ═══════════════════════════════════════════════════════════════

robot.set_speed(35)
target_distance = 20  # cm from wall

for i in range(100):
    distance = robot.get_distance()
    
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

robot.stop()


# ═══════════════════════════════════════════════════════════════
# CUSTOM BEHAVIOR: SEARCH AND APPROACH
# ═══════════════════════════════════════════════════════════════

# Scan for closest object
closest_distance = float('inf')
closest_angle = 0

for angle in range(0, 180, 15):
    robot.turn_right(0.1)
    time.sleep(0.2)
    
    distance = robot.get_distance()
    if distance and distance < closest_distance:
        closest_distance = distance
        closest_angle = angle

print(f"Closest object at {closest_angle}° - {closest_distance} cm")

# Approach the object
if closest_distance < 50:
    robot.buzzer.beep(0.1)
    robot.forward(duration=2)


# ═══════════════════════════════════════════════════════════════
# ERROR HANDLING
# ═══════════════════════════════════════════════════════════════

try:
    robot = RobotCar()
    robot.forward(duration=2)
    # ... your code ...
    
except KeyboardInterrupt:
    print("\n⚠️  Interrupted by user")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    
finally:
    robot.cleanup()  # Always cleanup
    print("Done!")


# ═══════════════════════════════════════════════════════════════
# USING INDIVIDUAL COMPONENTS (WITHOUT RobotCar)
# ═══════════════════════════════════════════════════════════════

import RPi.GPIO as GPIO
from components.motor_controller import MotorController
from components.ultrasonic_sensor import UltrasonicSensor

GPIO.setmode(GPIO.BCM)

# Create individual components
motors = MotorController()
sensor = UltrasonicSensor()

# Use them
motors.set_speed(50)
motors.forward(2)

distance = sensor.get_distance()
print(f"Distance: {distance} cm")

# Cleanup
motors.cleanup()
sensor.cleanup()
GPIO.cleanup()


# ═══════════════════════════════════════════════════════════════
# COMPLETE EXAMPLE: OBSTACLE AVOIDANCE WITH LCD FEEDBACK
# ═══════════════════════════════════════════════════════════════

from robot_car_oop import RobotCar
import time

robot = RobotCar(enable_lcd=True)

try:
    robot.set_speed(40)
    robot.lcd.display_message("Starting", "Obstacle Avoid")
    time.sleep(2)
    
    while True:
        distance = robot.get_distance()
        
        # Update LCD
        robot.lcd.write(f"Dist: {distance:.1f}cm", line=2)
        
        if distance and distance < 25:
            # Obstacle detected
            robot.lcd.write("OBSTACLE!", line=1)
            robot.buzzer.beep(0.05)
            robot.stop()
            time.sleep(0.2)
            
            # Back up and turn
            robot.backward(0.5)
            robot.turn_right(0.5)
            
            robot.lcd.write("Clear ahead", line=1)
        else:
            # Path clear
            robot.lcd.write("Moving", line=1)
            robot.forward()
        
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nStopped")

finally:
    robot.cleanup()


# ═══════════════════════════════════════════════════════════════
# TIPS AND TRICKS
# ═══════════════════════════════════════════════════════════════

# 1. Always call cleanup()
robot.cleanup()

# 2. Use try/finally to ensure cleanup
try:
    robot.forward(2)
finally:
    robot.cleanup()

# 3. Check sensor readings before using
distance = robot.get_distance()
if distance is not None:
    print(f"Valid reading: {distance} cm")

# 4. Use appropriate speeds for different surfaces
robot.set_speed(30)  # Smooth floor
robot.set_speed(50)  # Carpet
robot.set_speed(70)  # Outdoor

# 5. Add delays between movements
robot.forward(1)
time.sleep(0.2)  # Let robot settle
robot.turn_right(1)

# 6. Save battery - lower speeds
robot.set_speed(30)  # Uses less power

# 7. Test components individually first
# See examples/01_simple_movement.py

# 8. Enable only needed components
robot = RobotCar(enable_camera=False)  # Faster startup

# 9. Use LCD for debugging
robot.lcd.display_message("Debug", f"Var: {value}")

# 10. Handle Ctrl+C gracefully
signal.signal(signal.SIGINT, robot._signal_handler)

