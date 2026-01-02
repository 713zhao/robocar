# 🤖 Robot Car - Object-Oriented Python Implementation

## 📦 What Was Created

I've built a **complete object-oriented Python system** for your Raspberry Pi 4 robot car! Here's what you now have:

### 🏗️ Project Structure

```
makerobo_code/
├── 📄 robot_car_oop.py          ⭐ Main OOP robot class (interactive menu)
├── 📄 robot_car.py               Simple single-file version
│
├── 📁 components/                🎯 Modular component classes
│   ├── __init__.py
│   ├── motor_controller.py       DC motor control with PWM
│   ├── ultrasonic_sensor.py      HC-SR04 distance sensor
│   ├── buzzer.py                 Audio feedback
│   ├── camera.py                 Pi Camera + OpenCV
│   ├── lcd_display.py            I2C LCD1602 display
│   └── dht11_sensor.py           Temperature/humidity sensor
│
├── 📁 examples/                  📚 Example scripts
│   ├── 01_simple_movement.py     Basic movement patterns
│   ├── 02_obstacle_avoidance.py  Autonomous navigation
│   ├── 03_sensor_monitoring.py   Real-time sensor readings
│   ├── 04_camera_face_detection.py  Face detection demo
│   └── 05_custom_behaviors.py    Dance, wall-follow, scan
│
├── 📄 README_OOP.md              📖 Complete documentation
├── 📄 requirements.txt           Python dependencies
└── 📄 setup_oop.sh              🚀 Quick setup script
```

## 🎯 Key OOP Principles Implemented

### 1. **Encapsulation** 🔒
Each component class encapsulates its own hardware control:
- Private setup methods (`_setup()`)
- Public interface methods
- Clean resource cleanup

### 2. **Composition Over Inheritance** 🧩
The `RobotCar` class composes component objects:
```python
self.motors = MotorController()
self.ultrasonic = UltrasonicSensor()
self.buzzer = Buzzer()
self.camera = Camera()  # optional
```

### 3. **Single Responsibility Principle** 🎯
Each class has ONE clear job:
- `MotorController` → Controls motors
- `UltrasonicSensor` → Measures distance
- `Camera` → Handles imaging
- `RobotCar` → Coordinates everything

### 4. **Separation of Concerns** 🔀
- **Hardware layer**: Component classes
- **Behavior layer**: RobotCar methods
- **Application layer**: Example scripts

### 5. **Modularity** 🔌
Components work independently:
```python
# Use just motors
from components.motor_controller import MotorController
motors = MotorController()
motors.forward(2)

# Or use full robot
from robot_car_oop import RobotCar
robot = RobotCar()
robot.forward(2)
```

## 🚀 Quick Start

### 1. Run Setup (One Time)
```bash
cd /home/eric/makerobo_code
./setup_oop.sh
```

### 2. Run Main Program
```bash
python3 robot_car_oop.py
```

You'll get an interactive menu:
- ✅ Test motors and sensors
- 🤖 Run obstacle avoidance
- 👮 Patrol mode
- 📸 Camera/face detection
- 📊 Monitor sensors
- ⚙️  Set speed

### 3. Try Examples
```bash
# Simple movement
python3 examples/01_simple_movement.py

# Obstacle avoidance
python3 examples/02_obstacle_avoidance.py

# Sensor monitoring
python3 examples/03_sensor_monitoring.py

# Face detection (needs camera)
python3 examples/04_camera_face_detection.py

# Custom behaviors (dance, wall-follow, scan)
python3 examples/05_custom_behaviors.py
```

## 🎮 Component Classes

### MotorController
```python
from components.motor_controller import MotorController

motors = MotorController()
motors.set_speed(50)
motors.forward(duration=2)
motors.turn_right(duration=1)
motors.stop()
motors.cleanup()
```

### UltrasonicSensor
```python
from components.ultrasonic_sensor import UltrasonicSensor

sensor = UltrasonicSensor(trigger_pin=17, echo_pin=18)
distance = sensor.get_distance()  # Returns cm
is_close = sensor.is_obstacle_detected(threshold_cm=20)
sensor.cleanup()
```

### Buzzer
```python
from components.buzzer import Buzzer

buzzer = Buzzer(pin=26)
buzzer.beep(duration=0.1)
buzzer.alarm(count=3)
buzzer.beep_pattern([(0.1, 0.1), (0.2, 0.2)])
buzzer.cleanup()
```

### Camera
```python
from components.camera import Camera

camera = Camera(resolution=(640, 480))
frame = camera.capture_frame()
faces = camera.detect_faces(frame)
camera.save_image(frame, "photo.jpg")
camera.cleanup()
```

### LCDDisplay
```python
from components.lcd_display import LCDDisplay

lcd = LCDDisplay(address=0x27)
lcd.clear()
lcd.write("Hello", line=1)
lcd.write("Robot!", line=2)
lcd.display_message("Line 1", "Line 2")
lcd.cleanup()
```

### DHT11Sensor
```python
from components.dht11_sensor import DHT11Sensor

dht = DHT11Sensor(pin=4)
temp, humidity = dht.read()
print(f"Temperature: {temp}°C")
print(f"Humidity: {humidity}%")
dht.cleanup()
```

## 🎨 Main RobotCar Class

The main class that brings everything together:

```python
from robot_car_oop import RobotCar

# Initialize with optional components
robot = RobotCar(
    enable_camera=True,
    enable_lcd=True,
    enable_dht=True
)

# Basic movement
robot.set_speed(50)
robot.forward(duration=2)
robot.turn_left(duration=1)
robot.backward(duration=2)
robot.stop()

# Sensor readings
distance = robot.get_distance()
temp, humidity = robot.get_temperature_humidity()

# Autonomous modes
robot.obstacle_avoidance(threshold_cm=20, speed=40)
robot.patrol_mode(duration=30)

# Camera features
robot.capture_photo("photo.jpg")
robot.face_detection_mode(duration=30)

# Monitoring
robot.monitor_sensors(duration=60)
robot.display_status()

# Cleanup
robot.cleanup()
```

## 🔌 GPIO Pin Configuration (BCM Mode)

```python
# Motors (L298N H-Bridge)
MOTOR_LEFT_FORWARD   = 23
MOTOR_LEFT_BACKWARD  = 24
MOTOR_LEFT_ENABLE    = 25  # PWM
MOTOR_RIGHT_FORWARD  = 27
MOTOR_RIGHT_BACKWARD = 22
MOTOR_RIGHT_ENABLE   = 12  # PWM

# Sensors
ULTRASONIC_TRIGGER = 17
ULTRASONIC_ECHO    = 18
DHT11_PIN          = 4
BUZZER_PIN         = 26

# I2C (automatic)
# SDA = GPIO 2
# SCL = GPIO 3
LCD_I2C_ADDRESS = 0x27  # or 0x3F

# Camera uses CSI interface
```

## 🎯 Features

### ✅ Implemented
- ✅ Motor control with PWM speed
- ✅ Obstacle detection & avoidance
- ✅ Ultrasonic distance measurement
- ✅ Buzzer alerts & patterns
- ✅ Pi Camera integration
- ✅ Face detection with OpenCV
- ✅ LCD status display (I2C)
- ✅ DHT11 temperature/humidity
- ✅ Autonomous modes (patrol, avoid)
- ✅ Graceful shutdown handling
- ✅ Modular component architecture
- ✅ Error handling & retry logic

### 🎨 Custom Behaviors (in examples)
- 💃 Dance routine
- 🧱 Wall following
- 🔍 Area scanning
- 📸 Photo capture
- 👤 Face detection

## 🧪 Testing

### Test Individual Components
```bash
# Test motors
python3 -c "
import RPi.GPIO as GPIO
from components.motor_controller import MotorController
GPIO.setmode(GPIO.BCM)
m = MotorController()
m.set_speed(30)
m.forward(2)
m.cleanup()
GPIO.cleanup()
"

# Test ultrasonic
python3 -c "
import RPi.GPIO as GPIO
from components.ultrasonic_sensor import UltrasonicSensor
GPIO.setmode(GPIO.BCM)
s = UltrasonicSensor()
print(f'Distance: {s.get_distance()} cm')
GPIO.cleanup()
"
```

### Run Example Scripts
Each example is standalone and demonstrates specific features.

## 📚 Documentation

- **[README_OOP.md](README_OOP.md)** - Complete guide
- **[ROBOT_COMPONENTS_SUMMARY.md](ROBOT_COMPONENTS_SUMMARY.md)** - Hardware specs
- **[INSTALL_GUIDE_PI4.md](INSTALL_GUIDE_PI4.md)** - Pi4 setup
- **[PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md)** - Hardware compatibility

## 🔧 Customization

### Add New Component

1. Create class file:
```python
# components/my_sensor.py
import RPi.GPIO as GPIO

class MySensor:
    def __init__(self, pin: int):
        self.pin = pin
        self._setup()
        print("  ✓ MySensor initialized")
    
    def _setup(self):
        GPIO.setup(self.pin, GPIO.IN)
    
    def read(self):
        return GPIO.input(self.pin)
    
    def cleanup(self):
        pass
```

2. Add to `components/__init__.py`:
```python
from .my_sensor import MySensor
__all__ = [..., 'MySensor']
```

3. Use in robot:
```python
from components.my_sensor import MySensor
sensor = MySensor(pin=5)
value = sensor.read()
```

## 💡 Benefits of This OOP Design

### ✅ Maintainability
- Easy to find and fix bugs
- Clear separation of concerns
- Each file is focused and small

### ✅ Testability
- Components can be tested independently
- Mock components for unit testing
- Isolated hardware dependencies

### ✅ Reusability
- Use components in other projects
- Mix and match components
- Import only what you need

### ✅ Extensibility
- Add new components easily
- Extend existing classes
- Create custom behaviors

### ✅ Readability
- Clear class/method names
- Docstrings for all public methods
- Consistent coding style

## 🎓 Learning Resources

### Core Concepts Used
- **Classes & Objects**: Each component is a class
- **Composition**: RobotCar contains component objects
- **Encapsulation**: Private methods, public interfaces
- **Abstraction**: Hide complexity, expose simple API
- **Modularity**: Separate files for each component

### Python Features Used
- Type hints (`Optional[float]`, `tuple`)
- Context managers (implicit with cleanup)
- Exception handling
- Signal handling (Ctrl+C)
- Decorators (optional, can add)
- Properties (can add getters/setters)

## 🚨 Troubleshooting

### Import Error
```bash
export PYTHONPATH=/home/eric/makerobo_code:$PYTHONPATH
python3 robot_car_oop.py
```

### Camera Not Found
```bash
libcamera-hello  # Test camera
sudo raspi-config  # Enable camera
```

### I2C Device Not Found
```bash
sudo i2cdetect -y 1  # Scan for devices
# Check LCD address (0x27 or 0x3F)
```

### Permission Denied
```bash
sudo usermod -a -G gpio,i2c,spi $USER
# Logout and login again
```

## 🎉 What You Can Do Now

1. **Run the interactive menu** - `python3 robot_car_oop.py`
2. **Test components** - Run individual examples
3. **Create custom behaviors** - Extend the classes
4. **Add new sensors** - Follow the pattern
5. **Build complex programs** - Combine behaviors
6. **Learn OOP concepts** - Study the code structure

## 📝 Summary

You now have a **professional, modular, object-oriented robot car system** that:

- ✅ Follows OOP best practices
- ✅ Is easy to understand and maintain
- ✅ Can be extended with new components
- ✅ Includes comprehensive documentation
- ✅ Has working examples for every feature
- ✅ Handles errors gracefully
- ✅ Works on Raspberry Pi 4

**Next step**: Run `python3 robot_car_oop.py` and explore! 🚀

---

**Created**: January 2, 2026  
**Platform**: Raspberry Pi 4 with Pi OS Lite  
**Architecture**: Object-Oriented Python 3.11+
