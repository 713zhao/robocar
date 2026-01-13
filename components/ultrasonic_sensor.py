#!/usr/bin/env python3
"""
Ultrasonic Sensor Module (HC-SR04)
Measures distance using ultrasonic waves
"""

import RPi.GPIO as GPIO
import time
from typing import Optional


class UltrasonicSensor:
    """HC-SR04 ultrasonic distance sensor"""
    
    def __init__(self, trigger_pin: int = 17, echo_pin: int = 18):
        """
        Initialize ultrasonic sensor
        
        Args:
            trigger_pin: GPIO pin for trigger signal
            echo_pin: GPIO pin for echo signal
        """
        self.trigger_pin = trigger_pin
        self.echo_pin = echo_pin
        
        self._setup()
        print("  ✓ Ultrasonic sensor initialized")
    
    def _setup(self):
        """Configure GPIO pins"""
        GPIO.setup(self.trigger_pin, GPIO.OUT)
        GPIO.setup(self.echo_pin, GPIO.IN)
        GPIO.output(self.trigger_pin, GPIO.LOW)
    
    def get_distance(self, max_attempts: int = 3) -> Optional[float]:
        """
        Measure distance in centimeters
        
        Args:
            max_attempts: Maximum number of measurement attempts
            
        Returns:
            Distance in cm (2-400 cm range), or None if failed
        """
        for attempt in range(max_attempts):
            try:
                # Send 10us trigger pulse
                GPIO.output(self.trigger_pin, GPIO.HIGH)
                time.sleep(0.00001)
                GPIO.output(self.trigger_pin, GPIO.LOW)
                
                # Wait for echo start (with timeout)
                pulse_start = time.time()
                timeout_start = pulse_start + 0.1  # 100ms timeout
                while GPIO.input(self.echo_pin) == 0:
                    pulse_start = time.time()
                    if pulse_start > timeout_start:
                        break  # Timeout - try next attempt
                
                # Check if we timed out
                if pulse_start > timeout_start:
                    continue  # Try next attempt
                
                # Wait for echo end (with timeout)
                pulse_end = time.time()
                timeout_end = pulse_end + 0.1  # 100ms timeout
                while GPIO.input(self.echo_pin) == 1:
                    pulse_end = time.time()
                    if pulse_end > timeout_end:
                        break  # Timeout - try next attempt
                
                # Check if we timed out
                if pulse_end > timeout_end:
                    continue  # Try next attempt
                
                # Calculate distance
                pulse_duration = pulse_end - pulse_start
                distance = pulse_duration * 17150  # Speed of sound / 2
                distance = round(distance, 2)
                
                # Return if valid
                if 2 <= distance <= 400:
                    return distance
                    
            except Exception as e:
                if attempt == max_attempts - 1:
                    print(f"⚠️  Ultrasonic sensor error: {e}")
                continue
        
        return None
    
    def is_obstacle_detected(self, threshold_cm: float = 20) -> bool:
        """
        Check if obstacle is within threshold distance
        
        Args:
            threshold_cm: Distance threshold in cm
            
        Returns:
            True if obstacle detected within threshold
        """
        distance = self.get_distance()
        return distance is not None and distance < threshold_cm
    
    def cleanup(self):
        """Clean up resources (nothing specific needed for this sensor)"""
        pass
