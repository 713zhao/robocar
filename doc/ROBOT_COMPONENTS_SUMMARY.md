# Robot Car Components Summary

## Overview
This document provides a comprehensive summary of all components used to build the Raspberry Pi robot car, based on the datasheets in the `6.配套数据手册` folder.

---

## 🔌 Core Components

### 1. **Raspberry Pi**
- **Function**: Main controller/computer for the robot
- **Documentation**: wiringPi library manuals
  - `wiringPi用户手册V001.pdf`
  - `树莓派wiringPi库详解 - lulipro - 博客园.pdf`
- **Notes**: GPIO control library for interfacing with sensors and actuators

---

## 📷 Vision & Sensing

### 2. **Pi Camera Rev 1.3**
- **Model**: OV5647 sensor
- **Resolution**: 5MP (2592x1944)
- **Interface**: CSI (Camera Serial Interface)
- **Function**: Computer vision, object detection, face recognition
- **Library**: Picamera2, OpenCV

---

## 🌡️ Environmental Sensors

### 3. **DHT11 Temperature & Humidity Sensor**
- **Datasheet**: `Humiture sensor-DHT11 datasheet.pdf`
- **Function**: Measure ambient temperature and humidity
- **Output**: Digital signal
- **Range**: 
  - Temperature: 0-50°C (±2°C accuracy)
  - Humidity: 20-90% RH (±5% accuracy)

### 4. **BMP180 Barometric Pressure Sensor**
- **Datasheet**: `BMP180.pdf`
- **Function**: Measure atmospheric pressure and temperature
- **Interface**: I2C
- **Pressure Range**: 300-1100 hPa
- **Applications**: Altitude measurement, weather monitoring

### 5. **NTC Thermistor**
- **Datasheet**: `NTC Thermistor datasheet.pdf`
- **Function**: Temperature sensing (analog)
- **Type**: Negative Temperature Coefficient resistor
- **Characteristics**: Resistance decreases with temperature increase

---

## 🎯 Distance & Position Sensors

### 6. **HC-SR04 Ultrasonic Ranging Module**
- **Datasheet**: `Ultrasonic Ranging Module HC - SR04.pdf`
- **Function**: Obstacle detection, distance measurement
- **Range**: 2cm - 400cm
- **Accuracy**: ±3mm
- **Interface**: Digital trigger/echo pins
- **Applications**: Collision avoidance, autonomous navigation

### 7. **Linear Hall Sensor 49E**
- **Datasheet**: `Linear hall sensor 49E.pdf`
- **Function**: Magnetic field strength measurement (analog output)
- **Type**: Linear output hall effect sensor
- **Applications**: Position sensing, speed detection

### 8. **Hall Switch Sensor 44E**
- **Datasheet**: `switch hall sensor 44E datasheet.pdf`
- **Function**: Digital magnetic presence detection
- **Output**: ON/OFF switch based on magnetic field
- **Applications**: Proximity switch, rotation counting

### 9. **Reed Switch**
- **Datasheet**: `Reed Switch-FLEX-14.pdf`
- **Function**: Magnetic reed switch
- **Type**: Normally open contact, closes with magnet
- **Applications**: Door/window sensor, position detection

---

## 🕹️ Input Devices

### 10. **PS2 Joystick Module**
- **Datasheet**: `PS2-67800016.pdf`, `Joystick PS2-67800016.pdf`
- **Function**: 2-axis analog joystick with button
- **Outputs**: X-axis, Y-axis (analog), Z-button (digital)
- **Interface**: Analog voltage output (0-5V)
- **Applications**: Manual robot control

### 11. **Touch Switch TTP223**
- **Datasheet**: `Touch Switch-ttp223 datasheet.pdf`
- **Function**: Capacitive touch sensor
- **Type**: Touch-on/touch-off or momentary modes
- **Output**: Digital (HIGH/LOW)
- **Applications**: Touch-based control interface

### 12. **IR Receiver**
- **Datasheet**: `IR-Receiver .pdf`
- **Function**: Infrared remote control receiver
- **Frequency**: Typically 38kHz carrier
- **Applications**: Remote control input for robot

---

## 🎨 Color & Light Sensors

### 13. **TCS3200/TCS3210 Color Sensor**
- **Datasheet**: `TCS3200 TCS3210 .pdf`
- **Function**: RGB color detection and recognition
- **Type**: Programmable color light-to-frequency converter
- **Output**: Square wave frequency proportional to light intensity
- **Filters**: Red, Green, Blue, Clear (no filter)
- **Applications**: Color sorting, line following, object identification

---

## 💨 Gas Sensors

### 14. **MQ-2 Gas Sensor**
- **Datasheet**: `MQ-2 datasheet.pdf`
- **Function**: Combustible gas and smoke detection
- **Detects**: LPG, Propane, Methane, Hydrogen, Alcohol, Smoke
- **Output**: Analog voltage (concentration dependent)
- **Heating**: Requires warm-up time (~24-48 hours for accurate readings)

---

## 🔄 Analog-to-Digital Converters (ADC)

### 15. **PCF8591 8-bit ADC/DAC**
- **Datasheet**: `PCF8591.PDF`, `PCF8591 AD模块原理图.pdf`
- **Function**: 4-channel 8-bit Analog-to-Digital Converter with 1 DAC
- **Interface**: I2C bus
- **Inputs**: 4 analog input channels
- **Output**: 1 analog output channel (DAC)
- **Resolution**: 8-bit (0-255)
- **Applications**: Read analog sensors (potentiometer, thermistor, photoresistor)

### 16. **MCP3004 10-bit ADC**
- **Datasheet**: `MCP3004 datasheet.pdf`
- **Function**: 4-channel 10-bit Analog-to-Digital Converter
- **Interface**: SPI bus
- **Channels**: 4 single-ended or 2 differential inputs
- **Resolution**: 10-bit (0-1023)
- **Sample Rate**: 200 ksps max
- **Applications**: Higher precision analog sensor reading

---

## 🔧 Signal Processing & Comparators

### 17. **LM358 Dual Op-Amp**
- **Datasheet**: `LM358.pdf`
- **Function**: Dual operational amplifier
- **Configuration**: 2 independent op-amps in one package
- **Supply Voltage**: 3V - 32V
- **Applications**: Signal amplification, filtering, analog sensor conditioning

### 18. **LM393 Dual Comparator**
- **Datasheet**: `LM393.pdf`
- **Function**: Dual voltage comparator
- **Configuration**: 2 independent comparators
- **Output**: Open collector
- **Applications**: Threshold detection, sound detection, IR obstacle detection

---

## 🔌 Actuators & Output

### 19. **Relay Module**
- **Datasheet**: `relay datasheet.pdf`
- **Function**: Electrically controlled switch
- **Control**: Low voltage (3.3V/5V) signal controls high voltage/current load
- **Applications**: Motor control, high-power device switching, safety isolation

---

## 📱 Display & Interface

### 20. **LCD1602 Display**
- **Datasheet**: `lcd1602 .pdf`
- **Function**: 16x2 character LCD display
- **Characters**: 16 columns × 2 rows
- **Interface**: Parallel (6-8 pins) or I2C with PCF8574

### 21. **I2C LCD1602 with PCF8574**
- **Datasheet**: `I2C LCD1602-PCF8574 datasheet.pdf`
- **Function**: LCD1602 with I2C interface adapter
- **Advantage**: Only 2 wires (SDA, SCL) instead of 6-8 pins
- **Address**: Typically 0x27 or 0x3F
- **Applications**: Status display, sensor readings, debugging

---

## 🕐 Real-Time Clock

### 22. **DS1302 RTC Module**
- **Datasheet**: `DS1302.pdf`
- **Function**: Real-time clock and calendar
- **Interface**: 3-wire serial (SPI-like)
- **Battery**: CR2032 backup battery for timekeeping when powered off
- **Features**: Tracks seconds, minutes, hours, date, month, year
- **Applications**: Time-stamping, scheduled tasks, data logging

---

## 🎛️ Analog Components

### 23. **Potentiometer**
- **Documentation**: `potentiometer-construction-1317165052_500_344.png`
- **Function**: Variable resistor for manual analog control
- **Type**: Typically 10kΩ or 100kΩ
- **Applications**: Manual adjustment, calibration, analog input testing

---

## 📊 Component Categories Summary

| Category | Count | Components |
|----------|-------|------------|
| **Environmental Sensors** | 3 | DHT11, BMP180, NTC Thermistor |
| **Distance/Position** | 4 | HC-SR04, Hall 49E, Hall 44E, Reed Switch |
| **Input Devices** | 3 | PS2 Joystick, TTP223 Touch, IR Receiver |
| **Color/Light** | 1 | TCS3200/3210 |
| **Gas Sensors** | 1 | MQ-2 |
| **ADC Modules** | 2 | PCF8591 (8-bit), MCP3004 (10-bit) |
| **Signal Processing** | 2 | LM358 Op-Amp, LM393 Comparator |
| **Actuators** | 1 | Relay Module |
| **Display** | 2 | LCD1602, I2C LCD1602 |
| **Clock** | 1 | DS1302 RTC |
| **Analog Input** | 1 | Potentiometer |
| **Total** | **21** | **Distinct component types** |

---

## 🔌 Interface Types Used

### Digital Interfaces:
- **I2C**: BMP180, PCF8591, PCF8574 (LCD adapter), DS1302
- **SPI**: MCP3004
- **GPIO**: DHT11, HC-SR04, Touch Switch, Reed Switch, Relay
- **CSI**: Pi Camera

### Analog Interfaces (require ADC):
- **PCF8591/MCP3004**: Potentiometer, NTC Thermistor, Joystick, Color Sensor, Gas Sensor, Hall Sensors

---

## 🎯 Primary Robot Car Functions

### Navigation & Movement:
- **Obstacle Detection**: HC-SR04 Ultrasonic
- **Line Following**: TCS3200 Color Sensor
- **Remote Control**: IR Receiver, PS2 Joystick

### Environmental Monitoring:
- **Temperature/Humidity**: DHT11
- **Barometric Pressure**: BMP180
- **Gas Detection**: MQ-2

### Computer Vision:
- **Camera**: Pi Camera Rev 1.3
- **AI Features**: Face detection, object recognition, QR/barcode scanning

### User Interface:
- **Display**: LCD1602 (status, sensor data)
- **Input**: Touch switch, joystick, IR remote
- **Feedback**: Visual display, relay control

### Timing & Logging:
- **Real-Time Clock**: DS1302 for time-stamping and scheduling

---

## 📝 Notes

1. **Power Requirements**: Most sensors operate at 3.3V or 5V. Raspberry Pi GPIO is 3.3V - use level shifters if needed.

2. **ADC Requirement**: Raspberry Pi lacks built-in ADC, so analog sensors require PCF8591 or MCP3004.

3. **I2C Address Conflicts**: Multiple I2C devices should have unique addresses. Check defaults:
   - BMP180: 0x77
   - PCF8591: 0x48
   - PCF8574 (LCD): 0x27 or 0x3F
   - DS1302: Uses SPI-like interface (no I2C address)

4. **Library Dependencies**:
   - WiringPi: GPIO control (deprecated, use RPi.GPIO or lgpio)
   - Picamera2: Camera interface
   - OpenCV: Computer vision
   - smbus/smbus2: I2C communication
   - spidev: SPI communication

5. **Component Compatibility**: All components are confirmed compatible with Raspberry Pi 4 running Pi OS Lite (Debian Trixie).

---

## 🔗 Related Documentation

- [INSTALL_GUIDE_PI4.md](INSTALL_GUIDE_PI4.md) - Full installation guide
- [PI4_COMPATIBILITY_GUIDE.md](PI4_COMPATIBILITY_GUIDE.md) - Hardware compatibility details
- [SETUP_QUICK_LITE_REV13.md](SETUP_QUICK_LITE_REV13.md) - Quick setup for Pi 4 + Camera Rev 1.3
- [COMMANDS_CHEATSHEET.md](COMMANDS_CHEATSHEET.md) - Useful commands reference

---

**Document Created**: January 2, 2026  
**Based on**: Component datasheets in `6.配套数据手册` folder  
**Robot Platform**: Raspberry Pi 4 with Pi Camera Rev 1.3
