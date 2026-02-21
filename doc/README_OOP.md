# Robot Car - Object-Oriented Python Implementation

## 📋 Overview

This is a fully object-oriented Python implementation for controlling a Raspberry Pi 4 robot car with multiple sensors and actuators. The code is modular, maintainable, and follows OOP best practices.

## 🏗️ Architecture

### Component-Based Design

The project uses **composition over inheritance** with separate classes for each hardware component:

```
robot_car_oop.py (Main RobotCar class)
    ├── MotorController (DC motors with PWM speed control)
    ├── UltrasonicSensor (HC-SR04 distance sensor)
    ├── Buzzer (Audio feedback)
    ├── Camera (Pi Camera with OpenCV - optional)
    ├── LCDDisplay (I2C LCD1602 display - optional)
    └── DHT11Sensor (Temperature/humidity - optional)
```

### File Structure

```
makerobo_code/
├── robot_car_oop.py          # Main OOP robot car class
├── robot_car.py               # Simple single-file version
├── components/                # Component classes
│   ├── __init__.py
│   ├── motor_controller.py    # Motor control
│   ├── ultrasonic_sensor.py   # HC-SR04 sensor
│   ├── buzzer.py              # Buzzer control
│   ├── camera.py              # Pi Camera + OpenCV
│   ├── lcd_display.py         # I2C LCD display
│   └── dht11_sensor.py        # DHT11 sensor
├── requirements.txt           # Python dependencies
└── README_OOP.md             # This file
```

## 🔧 Hardware Components

### Core Components (Required)
- **Raspberry Pi 4** - Main controller
- **L298N Motor Driver** - Controls 2 DC motors
- **HC-SR04 Ultrasonic Sensor** - Distance measurement
- **Active Buzzer** - Audio feedback

### Optional Components
- **Pi Camera Rev 1.3** - Computer vision
- **I2C LCD1602 Display** - Status display
- **DHT11 Sensor** - Temperature/humidity

## 📦 Installation

### 1. Install System Dependencies

```bash
sudo apt update
sudo apt install -y python3-pip python3-dev python3-picamera2 
sudo apt install -y python3-opencv python3-numpy
sudo apt install -y i2c-tools python3-smbus
```

### 2. Install Python Packages

```bash
pip3 install -r requirements.txt
```

Or manually:

```bash
pip3 install RPi.GPIO
pip3 install adafruit-circuitpython-dht
pip3 install smbus2
pip3 install opencv-python
pip3 install numpy
```

### 3. Enable I2C Interface

```bash
sudo raspi-config
# Navigate to: Interface Options -> I2C -> Enable
```

### 4. Test Installation

```bash
# Test I2C devices
sudo i2cdetect -y 1

# Test camera
libcamera-hello
```

## 🎮 Usage

### Quick Start

```bash
# Run with all components
python3 robot_car_oop.py
```

The program will ask which optional components to enable:
- Camera (y/n)
- LCD Display (y/n)
- DHT11 Sensor (y/n)

### Interactive Menu

Once running, you'll see a menu with options:

1. **Test Basic Movement** - Test forward, backward, left, right
2. **Test Sensors** - Test ultrasonic, DHT11, buzzer
3. **Obstacle Avoidance Mode** - Autonomous navigation
4. **Patrol Mode** - Automated patrol pattern
5. **Monitor Sensors** - Real-time sensor monitoring
6. **Display Status** - Show current robot status
7. **Capture Photo** - Take a photo (requires camera)
8. **Face Detection Mode** - Detect faces (requires camera)
9. **Set Speed** - Adjust motor speed (0-100%)
0. **Exit** - Cleanup and exit

### Python API Examples

```python
from robot_car_oop import RobotCar

# Initialize robot with optional components
robot = RobotCar(
    enable_camera=True,
    enable_lcd=True,
    enable_dht=True
)

# Basic movement
robot.set_speed(50)
robot.forward(duration=2)
robot.turn_right(duration=1)
robot.backward(duration=2)
robot.stop()

# Get sensor readings
distance = robot.get_distance()
temp, humidity = robot.get_temperature_humidity()

# Autonomous modes
robot.obstacle_avoidance(threshold_cm=20, speed=40)
robot.patrol_mode(duration=30)

# Camera functions
robot.capture_photo("photo.jpg")
robot.face_detection_mode(duration=30)

# Cleanup when done
robot.cleanup()
```

### Using Individual Components

```python
import RPi.GPIO as GPIO
from components.motor_controller import MotorController
from components.ultrasonic_sensor import UltrasonicSensor
from components.camera import Camera

GPIO.setmode(GPIO.BCM)

# Use individual components
motors = MotorController()
motors.set_speed(50)
motors.forward(duration=2)
motors.cleanup()

sensor = UltrasonicSensor(trigger_pin=17, echo_pin=18)
distance = sensor.get_distance()
print(f"Distance: {distance} cm")
sensor.cleanup()

camera = Camera()
frame = camera.capture_frame()
camera.save_image(frame, "image.jpg")
camera.cleanup()

GPIO.cleanup()
```

## 🔌 GPIO Pin Configuration

### Default Pin Assignments (BCM Mode)

```python
# Motor Controller (L298N)
MOTOR_LEFT_FORWARD = 23
MOTOR_LEFT_BACKWARD = 24
MOTOR_LEFT_ENABLE = 25     # PWM
MOTOR_RIGHT_FORWARD = 27
MOTOR_RIGHT_BACKWARD = 22
MOTOR_RIGHT_ENABLE = 12    # PWM

# Ultrasonic Sensor (HC-SR04)
ULTRASONIC_TRIGGER = 17
ULTRASONIC_ECHO = 18

# Buzzer
BUZZER_PIN = 26

# DHT11 Sensor
DHT11_PIN = 4

# I2C (LCD Display)
# SDA = GPIO 2 (Pin 3)
# SCL = GPIO 3 (Pin 5)
LCD_I2C_ADDRESS = 0x27  # or 0x3F

# Camera
# Uses CSI interface (no GPIO pins)
```

### Customizing Pins

You can customize pins when initializing components:

```python
robot = RobotCar()

# Or initialize individual components with custom pins
motors = MotorController(
    left_forward=23,
    left_backward=24,
    left_enable=25,
    right_forward=27,
    right_backward=22,
    right_enable=12
)
```

## 🧪 Testing

### Test Individual Components

```bash
# Test motors only
python3 -c "
from components.motor_controller import MotorController
import RPi.GPIO as GPIO
import time
GPIO.setmode(GPIO.BCM)
motors = MotorController()
motors.set_speed(30)
motors.forward(2)
motors.cleanup()
GPIO.cleanup()
"

# Test ultrasonic sensor
python3 -c "
from components.ultrasonic_sensor import UltrasonicSensor
import RPi.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
sensor = UltrasonicSensor()
print(f'Distance: {sensor.get_distance()} cm')
sensor.cleanup()
GPIO.cleanup()
"
```

### Run Full Test Suite

Create a test file:

```python
#!/usr/bin/env python3
from robot_car_oop import RobotCar, test_basic_movement, test_sensors

robot = RobotCar(enable_lcd=True, enable_dht=True)
test_basic_movement(robot)
test_sensors(robot)
robot.cleanup()
```

## 🎓 OOP Principles Used

### 1. **Encapsulation**
- Each component is self-contained with private methods (`_setup`, `_write_cmd`)
- Clear public interfaces for interaction

### 2. **Composition**
- RobotCar class composes component objects
- Better than inheritance for this use case

### 3. **Single Responsibility**
- Each class has one clear responsibility
- MotorController: motor control
- UltrasonicSensor: distance measurement
- etc.

### 4. **Separation of Concerns**
- Hardware abstraction in component classes
- High-level behaviors in RobotCar class
- Easy to test and maintain

### 5. **Modularity**
- Components can be used independently
- Easy to add new components
- Optional components don't affect core functionality

## 🚀 Advanced Features

### Obstacle Avoidance Algorithm

```python
# Continuously scan for obstacles
# If obstacle < threshold:
#   1. Stop
#   2. Beep alert
#   3. Back up
#   4. Turn randomly left/right
#   5. Continue forward
robot.obstacle_avoidance(threshold_cm=20, speed=40)
```

### Face Detection

```python
# Uses OpenCV Haar Cascade
# Captures faces and saves images
# Alerts via buzzer when face detected
robot.face_detection_mode(duration=30)
```

### Sensor Monitoring

```python
# Real-time sensor readings
# Updates LCD display
# Logs distance, temperature, humidity
robot.monitor_sensors(duration=60)
```

## 🔧 Troubleshooting

### Import Errors

```bash
# If components import fails
export PYTHONPATH=/home/eric/makerobo_code:$PYTHONPATH
python3 robot_car_oop.py
```

### Camera Not Working

```bash
# Check camera connection
libcamera-hello

# Enable legacy camera (if needed)
sudo raspi-config
# Legacy Camera -> Enable
```

### I2C Device Not Found

```bash
# Scan for I2C devices
sudo i2cdetect -y 1

# If LCD not at 0x27, try 0x3F
# Or check connections
```

### DHT11 Read Errors

DHT11 sensors can be flaky. The code automatically retries failed reads. If persistent:
- Check wiring (VCC, GND, Data)
- Add 10kΩ pull-up resistor to data pin
- Try a different GPIO pin

### Motor Not Moving

- Check L298N power supply (separate from Pi)
- Verify GPIO pin connections
- Test motor driver independently
- Check enable jumpers on L298N

## 📚 Additional Resources

- [Pi4 Installation Guide](INSTALL_GUIDE_PI4.md)
- [Component Summary](ROBOT_COMPONENTS_SUMMARY.md)
- [Pi4 Compatibility Guide](PI4_COMPATIBILITY_GUIDE.md)
- [Command Cheatsheet](COMMANDS_CHEATSHEET.md)

## 📄 License

This project is provided as-is for educational purposes.

## 🤝 Contributing

To add a new component:

1. Create a new class in `components/`
2. Follow the existing pattern (setup, public methods, cleanup)
3. Add to `components/__init__.py`
4. Import and integrate in `robot_car_oop.py`

Example:

```python
# components/new_sensor.py
import RPi.GPIO as GPIO

class NewSensor:
    def __init__(self, pin: int):
        self.pin = pin
        self._setup()
    
    def _setup(self):
        GPIO.setup(self.pin, GPIO.IN)
    
    def read_value(self):
        return GPIO.input(self.pin)
    
    def cleanup(self):
        pass
```

---

**Created**: January 2, 2026  
**Platform**: Raspberry Pi 4 + Pi OS Lite (Debian Trixie)  
**Python**: 3.11+
