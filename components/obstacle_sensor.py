#!/usr/bin/env python3
"""
Infrared Obstacle Sensor Module
Digital obstacle detection sensors
"""

import RPi.GPIO as GPIO
from typing import Tuple


class ObstacleSensor:
    """Infrared obstacle detection sensors"""
    
    def __init__(self, left_pin: int = 12, right_pin: int = 16):
        """
        Initialize obstacle sensors
        
        Args:
            left_pin: GPIO pin for left sensor
            right_pin: GPIO pin for right sensor
        """
        self.left_pin = left_pin
        self.right_pin = right_pin
        
        self._setup()
        print("  ✓ Obstacle sensors initialized")
    
    def _setup(self):
        """Configure GPIO pins"""
        GPIO.setup(self.left_pin, GPIO.IN)
        GPIO.setup(self.right_pin, GPIO.IN)
    
    def read_left(self) -> bool:
        """
        Read left sensor
        
        Returns:
            True if obstacle detected, False if clear
        """
        # Sensors are active LOW (0 = detected, 1 = clear)
        state = GPIO.input(self.left_pin)
        return state == 0  # Active LOW
    
    def read_right(self) -> bool:
        """
        Read right sensor
        
        Returns:
            True if obstacle detected, False if clear
        """
        state = GPIO.input(self.right_pin)
        return state == 0  # Active LOW
    
    def read_both(self) -> Tuple[bool, bool]:
        """
        Read both sensors
        
        Returns:
            Tuple of (left_detected, right_detected)
        """
        return (self.read_left(), self.read_right())
    
    def is_obstacle_detected(self) -> bool:
        """
        Check if any obstacle detected
        
        Returns:
            True if either sensor detects obstacle
        """
        return self.read_left() or self.read_right()
    
    def get_obstacle_direction(self) -> str:
        """
        Get obstacle direction
        
        Returns:
            'left', 'right', 'both', or 'clear'
        """
        left, right = self.read_both()
        
        if left and right:
            return 'both'
        elif left:
            return 'left'
        elif right:
            return 'right'
        else:
            return 'clear'
    
    def cleanup(self):
        """Clean up resources"""
        pass
