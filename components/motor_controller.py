#!/usr/bin/env python3
"""
Motor Controller Module
Handles 4-wheel mecanum motor control using PCA9685 I2C PWM controller
Based on LOBOROBOT.py hardware configuration
"""

import time
import math
import smbus
from gpiozero import LED
from typing import Optional


class PCA9685:
    """PCA9685 PWM controller driver"""
    
    # Registers
    __SUBADR1 = 0x02
    __SUBADR2 = 0x03
    __SUBADR3 = 0x04
    __MODE1 = 0x00
    __PRESCALE = 0xFE
    __LED0_ON_L = 0x06
    __LED0_ON_H = 0x07
    __LED0_OFF_L = 0x08
    __LED0_OFF_H = 0x09
    __ALLLED_ON_L = 0xFA
    __ALLLED_ON_H = 0xFB
    __ALLLED_OFF_L = 0xFC
    __ALLLED_OFF_H = 0xFD

    def __init__(self, address=0x40, debug=False):
        self.bus = smbus.SMBus(1)
        self.address = address
        self.debug = debug
        if self.debug:
            print("Reseting PCA9685")
        self.write(self.__MODE1, 0x00)

    def write(self, reg, value):
        """Writes an 8-bit value to the specified register/address"""
        self.bus.write_byte_data(self.address, reg, value)
        if self.debug:
            print("I2C: Write 0x%02X to register 0x%02X" % (value, reg))

    def read(self, reg):
        """Read an unsigned byte from the I2C device"""
        result = self.bus.read_byte_data(self.address, reg)
        if self.debug:
            print("I2C: Device 0x%02X returned 0x%02X from reg 0x%02X" % (self.address, result & 0xFF, reg))
        return result

    def setPWMFreq(self, freq):
        """Sets the PWM frequency"""
        prescaleval = 25000000.0  # 25MHz
        prescaleval /= 4096.0  # 12-bit
        prescaleval /= float(freq)
        prescaleval -= 1.0
        if self.debug:
            print("Setting PWM frequency to %d Hz" % freq)
            print("Estimated pre-scale: %d" % prescaleval)
        prescale = math.floor(prescaleval + 0.5)
        if self.debug:
            print("Final pre-scale: %d" % prescale)

        oldmode = self.read(self.__MODE1)
        newmode = (oldmode & 0x7F) | 0x10  # sleep
        self.write(self.__MODE1, newmode)  # go to sleep
        self.write(self.__PRESCALE, int(math.floor(prescale)))
        self.write(self.__MODE1, oldmode)
        time.sleep(0.005)
        self.write(self.__MODE1, oldmode | 0x80)

    def setPWM(self, channel, on, off):
        """Sets a single PWM channel"""
        self.write(self.__LED0_ON_L + 4 * channel, on & 0xFF)
        self.write(self.__LED0_ON_H + 4 * channel, on >> 8)
        self.write(self.__LED0_OFF_L + 4 * channel, off & 0xFF)
        self.write(self.__LED0_OFF_H + 4 * channel, off >> 8)
        if self.debug:
            print("channel: %d  LED_ON: %d LED_OFF: %d" % (channel, on, off))

    def setDutycycle(self, channel, pulse):
        """Set PWM duty cycle percentage (0-100)"""
        self.setPWM(channel, 0, int(pulse * (4096 / 100)))

    def setLevel(self, channel, value):
        """Set digital level (0 or 1)"""
        if value == 1:
            self.setPWM(channel, 0, 4095)
        else:
            self.setPWM(channel, 0, 0)


class MotorController:
    """Controls 4-wheel mecanum motors using PCA9685"""
    
    def __init__(self, debug=True):
        """Initialize 4-wheel mecanum motor controller"""
        self.debug = debug
        # Motor A (front-left)
        self.PWMA = 0
        self.AIN1 = 2
        self.AIN2 = 1

        # Motor B (front-right)
        self.PWMB = 5
        self.BIN1 = 3
        self.BIN2 = 4

        # Motor C (rear-left)
        self.PWMC = 6
        self.CIN2 = 7
        self.CIN1 = 8

        # Motor D (rear-right)
        self.PWMD = 11
        self.DIN1 = 25  # GPIO
        self.DIN2 = 24  # GPIO
        
        self.speed = 50  # Default speed 0-100%
        
        # Initialize PCA9685
        self.pwm = PCA9685(0x40, debug=False)
        self.pwm.setPWMFreq(50)
        
        # Setup GPIO for Motor D direction
        # Need to set pin_factory to prevent GPIO busy error
        from gpiozero.pins.rpigpio import RPiGPIOFactory
        from gpiozero import Device
        Device.pin_factory = RPiGPIOFactory()
        
        self.motorD1 = LED(self.DIN1)
        self.motorD2 = LED(self.DIN2)
        
        print("  ✓ Motor controller initialized (PCA9685)")
    
    def _motor_run(self, motor, direction, speed):
        """
        Run individual motor
        
        Args:
            motor: Motor number (0=A, 1=B, 2=C, 3=D)
            direction: 'forward' or 'backward'
            speed: Speed percentage (0-100)
        """
        if speed > 100:
            return
            
        if motor == 0:  # Motor A
            self.pwm.setDutycycle(self.PWMA, speed)
            if direction == 'forward':
                self.pwm.setLevel(self.AIN1, 0)
                self.pwm.setLevel(self.AIN2, 1)
            else:
                self.pwm.setLevel(self.AIN1, 1)
                self.pwm.setLevel(self.AIN2, 0)
                
        elif motor == 1:  # Motor B
            self.pwm.setDutycycle(self.PWMB, speed)
            if direction == 'forward':
                self.pwm.setLevel(self.BIN1, 1)
                self.pwm.setLevel(self.BIN2, 0)
            else:
                self.pwm.setLevel(self.BIN1, 0)
                self.pwm.setLevel(self.BIN2, 1)
                
        elif motor == 2:  # Motor C
            self.pwm.setDutycycle(self.PWMC, speed)
            if direction == 'forward':
                self.pwm.setLevel(self.CIN1, 1)
                self.pwm.setLevel(self.CIN2, 0)
            else:
                self.pwm.setLevel(self.CIN1, 0)
                self.pwm.setLevel(self.CIN2, 1)
                
        elif motor == 3:  # Motor D
            self.pwm.setDutycycle(self.PWMD, speed)
            if direction == 'forward':
                self.motorD1.off()
                self.motorD2.on()
            else:
                self.motorD1.on()
                self.motorD2.off()
    
    def _motor_stop(self, motor):
        """Stop individual motor"""
        if motor == 0:
            self.pwm.setDutycycle(self.PWMA, 0)
        elif motor == 1:
            self.pwm.setDutycycle(self.PWMB, 0)
        elif motor == 2:
            self.pwm.setDutycycle(self.PWMC, 0)
        elif motor == 3:
            self.pwm.setDutycycle(self.PWMD, 0)
    
    def set_speed(self, speed: int):
        """
        Set motor speed
        
        Args:
            speed: Speed percentage (0-100)
        """
        old_speed = self.speed
        self.speed = max(0, min(100, speed))
        if self.debug and old_speed != self.speed:
            print(f"  [MOTOR] Speed changed: {old_speed}% -> {self.speed}%")
    
    def forward(self, duration: Optional[float] = None):
        """
        Move forward
        
        Args:
            duration: Optional duration in seconds
        """
        if self.debug:
            print(f"  [MOTOR] forward() called, speed={self.speed}%{f', duration={duration}s' if duration else ''}")
        for motor in range(4):
            self._motor_run(motor, 'forward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def backward(self, duration: Optional[float] = None):
        """
        Move backward
        
        Args:
            duration: Optional duration in seconds
        """
        if self.debug:
            print(f"  [MOTOR] backward() called, speed={self.speed}%{f', duration={duration}s' if duration else ''}")
        for motor in range(4):
            self._motor_run(motor, 'backward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def turn_left(self, duration: Optional[float] = None):
        """
        Turn left (rotate in place)
        
        Args:
            duration: Optional duration in seconds
        """
        if self.debug:
            print(f"  [MOTOR] turn_left() called, speed={self.speed}%{f', duration={duration}s' if duration else ''}")
        self._motor_run(0, 'backward', self.speed)
        self._motor_run(1, 'forward', self.speed)
        self._motor_run(2, 'backward', self.speed)
        self._motor_run(3, 'forward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def turn_right(self, duration: Optional[float] = None):
        """
        Turn right (rotate in place)
        
        Args:
            duration: Optional duration in seconds
        """
        if self.debug:
            print(f"  [MOTOR] turn_right() called, speed={self.speed}%{f', duration={duration}s' if duration else ''}")
        self._motor_run(0, 'forward', self.speed)
        self._motor_run(1, 'backward', self.speed)
        self._motor_run(2, 'forward', self.speed)
        self._motor_run(3, 'backward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def strafe_left(self, duration: Optional[float] = None):
        """
        Strafe left (mecanum wheels)
        
        Args:
            duration: Optional duration in seconds
        """
        self._motor_run(0, 'backward', self.speed)
        self._motor_run(1, 'forward', self.speed)
        self._motor_run(2, 'forward', self.speed)
        self._motor_run(3, 'backward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def strafe_right(self, duration: Optional[float] = None):
        """
        Strafe right (mecanum wheels)
        
        Args:
            duration: Optional duration in seconds
        """
        self._motor_run(0, 'forward', self.speed)
        self._motor_run(1, 'backward', self.speed)
        self._motor_run(2, 'backward', self.speed)
        self._motor_run(3, 'forward', self.speed)
        
        if duration:
            time.sleep(duration)
            self.stop()
    
    def stop(self):
        """Stop all motors"""
        if self.debug:
            print(f"  [MOTOR] stop() called - stopping all 4 motors")
        for motor in range(4):
            self._motor_stop(motor)
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()

