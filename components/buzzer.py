#!/usr/bin/env python3
"""
Buzzer Module
Simple active or passive buzzer control
"""

import RPi.GPIO as GPIO
import time


class Buzzer:
    """Active/Passive buzzer controller"""
    
    def __init__(self, pin: int = 17):
        """
        Initialize buzzer
        
        Args:
            pin: GPIO pin for buzzer control
        """
        self.pin = pin
        self._setup()
        print("  ✓ Buzzer initialized")
    
    def _setup(self):
        """Configure GPIO pin"""
        GPIO.setup(self.pin, GPIO.OUT)
        GPIO.output(self.pin, GPIO.LOW)
    
    def beep(self, duration: float = 0.1):
        """
        Single beep
        
        Args:
            duration: Beep duration in seconds
        """
        GPIO.output(self.pin, GPIO.HIGH)
        time.sleep(duration)
        GPIO.output(self.pin, GPIO.LOW)
    
    def beep_pattern(self, pattern: list):
        """
        Play beep pattern
        
        Args:
            pattern: List of (on_time, off_time) tuples in seconds
        """
        for on_time, off_time in pattern:
            GPIO.output(self.pin, GPIO.HIGH)
            time.sleep(on_time)
            GPIO.output(self.pin, GPIO.LOW)
            time.sleep(off_time)
    
    def alarm(self, count: int = 3):
        """
        Sound alarm beeps
        
        Args:
            count: Number of beeps
        """
        for _ in range(count):
            self.beep(0.1)
            time.sleep(0.1)
    
    def on(self):
        """Turn buzzer on"""
        GPIO.output(self.pin, GPIO.HIGH)
    
    def off(self):
        """Turn buzzer off"""
        GPIO.output(self.pin, GPIO.LOW)
    
    def cleanup(self):
        """Clean up resources"""
        try:
            self.off()
        except RuntimeError:
            # GPIO already cleaned up
            pass
