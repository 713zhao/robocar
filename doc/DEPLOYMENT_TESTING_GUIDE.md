# 🚀 Robot Car Deployment & Testing Guide

## ✅ Deployment Complete!

All software has been installed and configured. Now let's test the hardware connections.

---

## 📋 Deployment Status

### System Software
- ✅ Python 3.13.5 installed
- ✅ pip3 installed
- ✅ RPi.GPIO 0.7.1 installed
- ✅ Picamera2 installed
- ✅ OpenCV installed
- ✅ I2C tools installed
- ✅ DHT11 libraries installed
- ✅ I2C interface enabled
- ✅ Python path configured

### Project Files
- ✅ All component classes created
- ✅ Main robot_car_oop.py ready
- ✅ 5 example scripts ready
- ✅ Documentation complete
- ✅ Test script created

---

## 🔌 Hardware Connection Guide

Before testing, ensure your hardware is connected as follows:

### Motor Driver (L298N)
```
Raspberry Pi          L298N Motor Driver
GPIO 23 (BCM)    →   IN1 (Left Motor Forward)
GPIO 24 (BCM)    →   IN2 (Left Motor Backward)
GPIO 25 (BCM)    →   ENA (Left Motor Enable/Speed)
GPIO 27 (BCM)    →   IN3 (Right Motor Forward)
GPIO 22 (BCM)    →   IN4 (Right Motor Backward)
GPIO 12 (BCM)    →   ENB (Right Motor Enable/Speed)
GND              →   GND
```

**Power:**
- L298N: Connect external 7-12V power supply
- Enable jumpers on ENA/ENB if not using PWM speed control
- **IMPORTANT:** Do NOT power motors from Pi's 5V!

### Ultrasonic Sensor (HC-SR04)
```
Raspberry Pi          HC-SR04
GPIO 17 (BCM)    →   Trig
GPIO 18 (BCM)    →   Echo
5V               →   VCC
GND              →   GND
```

**Note:** If Echo output is 5V, use voltage divider (2kΩ + 1kΩ resistors) to protect Pi's 3.3V GPIO!

### Buzzer
```
Raspberry Pi          Buzzer
GPIO 26 (BCM)    →   Signal (+)
GND              →   GND (-)
```

### Pi Camera Rev 1.3
```
Connect to CSI port (ribbon cable)
- Blue side faces PCB
- Camera sensor faces away from PCB
```

### I2C LCD Display (Optional)
```
Raspberry Pi          LCD1602 I2C
GPIO 2 (SDA)     →   SDA
GPIO 3 (SCL)     →   SCL
5V               →   VCC
GND              →   GND
```

### DHT11 Sensor (Optional)
```
Raspberry Pi          DHT11
GPIO 4 (BCM)     →   Data
3.3V             →   VCC
GND              →   GND
```

**Note:** Add 10kΩ pull-up resistor between Data and VCC for reliable readings

---

## 🧪 Step-by-Step Testing

### Step 1: Run Hardware Connection Test

This tests each component WITHOUT moving the robot:

```bash
cd /home/eric/makerobo_code
sudo python3 test_hardware_connections.py
```

**What it tests:**
1. ✅ GPIO setup
2. ✅ Motor controller pins (no movement)
3. ✅ Ultrasonic sensor (5 readings)
4. ✅ Buzzer (3 beeps)
5. ✅ Camera (optional, captures test image)
6. ✅ LCD display (optional, shows test message)
7. ✅ DHT11 sensor (optional, 3 readings)

**Expected output:**
```
🎉 ALL REQUIRED COMPONENTS WORKING!
✅ Robot car is ready to use
```

---

### Step 2: Test Individual Components

If any component fails, test it individually:

#### Test Motors (Safe - no movement)
```bash
cd /home/eric/makerobo_code
sudo python3 << 'EOF'
import sys
sys.path.insert(0, '/home/eric/makerobo_code')
import RPi.GPIO as GPIO
from components.motor_controller import MotorController

GPIO.setmode(GPIO.BCM)
motors = MotorController()
print("Motors initialized - pins configured")
motors.cleanup()
GPIO.cleanup()
print("✅ Test passed")
EOF
```

#### Test Ultrasonic Sensor
```bash
sudo python3 << 'EOF'
import sys
sys.path.insert(0, '/home/eric/makerobo_code')
import RPi.GPIO as GPIO
from components.ultrasonic_sensor import UltrasonicSensor

GPIO.setmode(GPIO.BCM)
sensor = UltrasonicSensor()
distance = sensor.get_distance()
print(f"Distance: {distance} cm")
sensor.cleanup()
GPIO.cleanup()
EOF
```

#### Test Buzzer
```bash
sudo python3 << 'EOF'
import sys
sys.path.insert(0, '/home/eric/makerobo_code')
import RPi.GPIO as GPIO
from components.buzzer import Buzzer
import time

GPIO.setmode(GPIO.BCM)
buzzer = Buzzer()
buzzer.beep(0.2)
buzzer.cleanup()
GPIO.cleanup()
print("✅ Did you hear the beep?")
EOF
```

#### Check I2C Devices
```bash
sudo i2cdetect -y 1
```
Should show LCD at address 0x27 or 0x3F

---

### Step 3: Test Motor Movement (CAREFUL!)

**⚠️ WARNING:** This will actually move the motors!
- Place robot on blocks so wheels don't touch ground
- Keep hands clear of moving parts
- Have emergency stop ready (Ctrl+C)

```bash
cd /home/eric/makerobo_code
sudo python3 examples/01_simple_movement.py
```

**What happens:**
- Robot moves in square pattern (4 sides)
- Robot moves in circle pattern
- Each movement lasts 2-5 seconds
- Motors should run smoothly

**If motors don't move:**
- Check power supply to L298N
- Verify motor connections
- Check enable jumpers on L298N
- Ensure motor power is separate from Pi power

---

### Step 4: Test Obstacle Avoidance

**⚠️ WARNING:** Robot will move autonomously!
- Clear area of obstacles
- Be ready to stop with Ctrl+C
- Monitor robot's behavior

```bash
cd /home/eric/makerobo_code
sudo python3 examples/02_obstacle_avoidance.py
```

**Expected behavior:**
1. Robot moves forward
2. When obstacle < 25cm: stops, beeps, backs up, turns
3. Continues moving forward
4. Repeats until you stop it

---

### Step 5: Test Sensor Monitoring

Tests sensors without movement:

```bash
sudo python3 examples/03_sensor_monitoring.py
```

Shows real-time readings from:
- Ultrasonic distance
- Temperature (if DHT11 connected)
- Humidity (if DHT11 connected)
- LCD display (if connected)

---

### Step 6: Full Robot Car Program

Run the complete interactive program:

```bash
cd /home/eric/makerobo_code
sudo python3 robot_car_oop.py
```

**Interactive Menu Options:**
1. Test Basic Movement
2. Test Sensors
3. Obstacle Avoidance Mode
4. Patrol Mode
5. Monitor Sensors
6. Display Status
7. Capture Photo (if camera enabled)
8. Face Detection Mode (if camera enabled)
9. Set Speed
0. Exit

---

## 🔧 Troubleshooting

### Motors not moving
```
Check:
- External power supply connected to L298N (7-12V)
- Enable jumpers on ENA/ENB (if present)
- Motor wires connected to OUT1-4
- GPIO connections to IN1-4, ENA, ENB
- Try swapping motor +/- wires if direction is wrong
```

### Ultrasonic not reading
```
Check:
- VCC to 5V, GND to GND
- Trig to GPIO 17, Echo to GPIO 18
- Voltage divider on Echo if sensor outputs 5V
- Object placed 10-400cm from sensor
```

### Buzzer not beeping
```
Check:
- Signal to GPIO 26, GND to GND
- Polarity correct (+ to signal, - to GND)
- Active buzzer vs passive (use active)
- Run as sudo (GPIO needs permissions)
```

### I2C LCD not found
```
Check:
- SDA to GPIO 2, SCL to GPIO 3
- Power: 5V to VCC, GND to GND
- Run: sudo i2cdetect -y 1
- Try address 0x27 or 0x3F in code
- Check I2C is enabled: sudo raspi-config
```

### DHT11 no readings
```
Check:
- Data to GPIO 4, VCC to 3.3V, GND to GND
- 10kΩ pull-up resistor between Data and VCC
- Sensor needs 2 seconds between readings
- Try different GPIO pin
```

### Camera not working
```
Check:
- Ribbon cable connection (blue side to PCB)
- Camera enabled: sudo raspi-config
- Test with: libcamera-hello
- Run with: sudo python3 (camera needs permissions)
```

### Permission denied errors
```
Solution:
- Always run with sudo: sudo python3 script.py
- Or add user to gpio group:
  sudo usermod -a -G gpio,i2c,spi $USER
  (logout and login again)
```

---

## 📊 Testing Checklist

Print this and check off as you test:

- [ ] Hardware connections verified
- [ ] Power supply connected (motors separate from Pi)
- [ ] Run test_hardware_connections.py
- [ ] GPIO test passed
- [ ] Motor pins configured (no errors)
- [ ] Ultrasonic reads distance correctly
- [ ] Buzzer beeps audible
- [ ] Camera optional test (if using)
- [ ] LCD optional test (if using)
- [ ] DHT11 optional test (if using)
- [ ] Motor movement test (on blocks!)
- [ ] Square pattern works
- [ ] Circle pattern works
- [ ] Obstacle avoidance works
- [ ] Sensor monitoring works
- [ ] Full program runs successfully

---

## 🎯 Next Steps After Testing

Once all tests pass:

1. **Learn the API**
   - Read [README_OOP.md](README_OOP.md)
   - Check [QUICK_REFERENCE.py](QUICK_REFERENCE.py)

2. **Try Examples**
   - Run all 5 example scripts
   - Modify examples to learn

3. **Build Custom Behaviors**
   - Edit examples/05_custom_behaviors.py
   - Create your own movement patterns
   - Add new autonomous modes

4. **Add New Components**
   - Follow the component class pattern
   - Create new sensor/actuator classes
   - Integrate into RobotCar class

5. **Create Projects**
   - Line following robot
   - Object tracking
   - Maze solver
   - Remote controlled car
   - Autonomous delivery robot

---

## 📞 Getting Help

If you encounter issues:

1. **Check Documentation**
   - [BUILD_COMPLETE.md](BUILD_COMPLETE.md)
   - [README_OOP.md](README_OOP.md)
   - [PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md)

2. **Run Diagnostics**
   ```bash
   sudo python3 test_hardware_connections.py
   ```

3. **Check Connections**
   - Verify GPIO pin numbers (BCM mode)
   - Check power supplies
   - Test components individually

4. **Review Error Messages**
   - Python shows which component failed
   - Check that component's wiring
   - Verify library installation

---

## ✅ Deployment Complete!

Your robot car is now:
- ✅ Software installed
- ✅ Libraries configured
- ✅ Test scripts ready
- ✅ Documentation complete

**Next step:**
```bash
sudo python3 test_hardware_connections.py
```

Good luck and have fun building! 🤖🚀

---

**Last Updated**: January 2, 2026  
**Platform**: Raspberry Pi 4 with Pi OS Lite (Debian Trixie)  
**Status**: Ready for hardware testing
