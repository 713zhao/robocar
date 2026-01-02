#!/usr/bin/env python3
"""
Camera Servo Module
Controls pan and tilt servos for camera head movement using PCA9685
"""

import time
import math
import smbus


class PCA9685:
    """PCA9685 PWM controller driver"""
    
    # Registers
    __MODE1 = 0x00
    __PRESCALE = 0xFE
    __LED0_ON_L = 0x06
    __LED0_ON_H = 0x07
    __LED0_OFF_L = 0x08
    __LED0_OFF_H = 0x09

    def __init__(self, address=0x40, debug=False):
        self.bus = smbus.SMBus(1)
        self.address = address
        self.debug = debug
        self.write(self.__MODE1, 0x00)

    def write(self, reg, value):
        """Writes an 8-bit value to the specified register/address"""
        self.bus.write_byte_data(self.address, reg, value)

    def read(self, reg):
        """Read an unsigned byte from the I2C device"""
        result = self.bus.read_byte_data(self.address, reg)
        return result

    def setPWMFreq(self, freq):
        """Sets the PWM frequency"""
        prescaleval = 25000000.0  # 25MHz
        prescaleval /= 4096.0  # 12-bit
        prescaleval /= float(freq)
        prescaleval -= 1.0
        prescale = math.floor(prescaleval + 0.5)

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


class CameraServo:
    """Controls camera pan and tilt servos"""
    
    def __init__(self, pan_channel: int = 10, tilt_channel: int = 9):
        """
        Initialize camera servo controller
        
        Args:
            pan_channel: PCA9685 channel for horizontal pan (default 10)
            tilt_channel: PCA9685 channel for vertical tilt (default 9)
        """
        self.pan_channel = pan_channel
        self.tilt_channel = tilt_channel
        
        # Current positions (90 = center)
        self.pan_angle = 90
        self.tilt_angle = 90
        
        # Angle limits
        self.pan_min = 0
        self.pan_max = 180
        self.tilt_min = 45
        self.tilt_max = 135
        
        # Initialize PCA9685
        self.pwm = PCA9685(0x40, debug=False)
        self.pwm.setPWMFreq(50)
        
        # Center camera on startup
        self.center()
        
        print("  ✓ Camera servo initialized")
    
    def _set_servo_angle(self, channel: int, angle: int):
        """
        Set servo angle
        
        Args:
            channel: PCA9685 channel
            angle: Angle in degrees (0-180)
        """
        # Convert angle to pulse width (500-2500us for 0-180 degrees)
        # PCA9685: 4096 steps per 20ms period at 50Hz
        pulse = 4096 * ((angle * 11) + 500) / 20000
        self.pwm.setPWM(channel, 0, int(pulse))
    
    def set_pan(self, angle: int, smooth: bool = False, speed: int = 2):
        """
        Set pan (horizontal) angle
        
        Args:
            angle: Angle in degrees (0-180, 90=center)
            smooth: If True, move smoothly to target angle
            speed: Speed of smooth movement (degrees per step, 1-5 recommended)
        """
        angle = max(self.pan_min, min(self.pan_max, angle))
        
        if smooth:
            self._move_smooth(self.pan_channel, self.pan_angle, angle, speed)
        else:
            self._set_servo_angle(self.pan_channel, angle)
        
        self.pan_angle = angle
    
    def set_tilt(self, angle: int, smooth: bool = False, speed: int = 2):
        """
        Set tilt (vertical) angle
        
        Args:
            angle: Angle in degrees (45-135, 90=center)
            smooth: If True, move smoothly to target angle
            speed: Speed of smooth movement (degrees per step, 1-5 recommended)
        """
        angle = max(self.tilt_min, min(self.tilt_max, angle))
        
        if smooth:
            self._move_smooth(self.tilt_channel, self.tilt_angle, angle, speed)
        else:
            self._set_servo_angle(self.tilt_channel, angle)
        
        self.tilt_angle = angle
    
    def _move_smooth(self, channel: int, start_angle: int, end_angle: int, speed: int):
        """
        Move servo smoothly from start to end angle
        
        Args:
            channel: PCA9685 channel
            start_angle: Starting angle
            end_angle: Target angle
            speed: Degrees per step (lower = smoother/slower)
        """
        if start_angle == end_angle:
            return
        
        step = speed if end_angle > start_angle else -speed
        current = start_angle
        
        while (step > 0 and current < end_angle) or (step < 0 and current > end_angle):
            self._set_servo_angle(channel, int(current))
            current += step
            time.sleep(0.05)  # 50ms delay between steps (slower)
        
        # Set final position
        self._set_servo_angle(channel, end_angle)
    
    def set_position(self, pan: int, tilt: int, smooth: bool = False, speed: int = 2):
        """
        Set both pan and tilt angles
        
        Args:
            pan: Pan angle (0-180)
            tilt: Tilt angle (45-135)
            smooth: If True, move smoothly
            speed: Speed of movement (degrees per step, 1-5 recommended)
        """
        self.set_pan(pan, smooth=smooth, speed=speed)
        time.sleep(0.05)  # Small delay between movements
        self.set_tilt(tilt, smooth=smooth, speed=speed)
    
    def center(self, smooth: bool = False):
        """
        Center both servos
        
        Args:
            smooth: If True, move smoothly to center
        """
        self.set_position(90, 90, smooth=smooth)
    
    def look_left(self, amount: int = 30, smooth: bool = True):
        """
        Turn camera to look left
        
        Args:
            amount: Degrees to turn left
            smooth: If True, move smoothly
        """
        self.set_pan(self.pan_angle + amount, smooth=smooth)
    
    def look_right(self, amount: int = 30, smooth: bool = True):
        """
        Turn camera to look right
        
        Args:
            amount: Degrees to turn right
            smooth: If True, move smoothly
        """
        self.set_pan(self.pan_angle - amount, smooth=smooth)
    
    def look_up(self, amount: int = 15, smooth: bool = True):
        """
        Tilt camera up
        
        Args:
            amount: Degrees to tilt up
            smooth: If True, move smoothly
        """
        self.set_tilt(self.tilt_angle - amount, smooth=smooth)
    
    def look_down(self, amount: int = 15, smooth: bool = True):
        """
        Tilt camera down
        
        Args:
            amount: Degrees to tilt down
            smooth: If True, move smoothly
        """
        self.set_tilt(self.tilt_angle + amount, smooth=smooth)
    
    def scan_horizontal(self, delay: float = 0.5, smooth: bool = True):
        """
        Scan camera horizontally
        
        Args:
            delay: Delay between positions
            smooth: If True, move smoothly
        """
        angles = [45, 90, 135, 90]
        for angle in angles:
            self.set_pan(angle, smooth=smooth)
            time.sleep(delay)
    
    def scan_vertical(self, delay: float = 0.5, smooth: bool = True):
        """
        Scan camera vertically
        
        Args:
            delay: Delay between positions
            smooth: If True, move smoothly
        """
        angles = [60, 90, 120, 90]
        for angle in angles:
            self.set_tilt(angle, smooth=smooth)
            time.sleep(delay)
    
    def get_position(self):
        """Get current position"""
        return (self.pan_angle, self.tilt_angle)
    
    def cleanup(self):
        """Clean up resources"""
        self.center()
