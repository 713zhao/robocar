#!/usr/bin/env python3
"""
Infrared Obstacle Sensor Module
Digital obstacle detection sensors with hysteresis/debouncing
"""

import RPi.GPIO as GPIO
from typing import Tuple
import time


class ObstacleSensor:
    """Infrared obstacle detection sensors with hysteresis"""
    
    def __init__(self, left_pin: int = 12, right_pin: int = 16, 
                 debounce_time_ms: int = 50, confirm_readings: int = 3):
        """
        Initialize obstacle sensors with hysteresis
        
        Args:
            left_pin: GPIO pin for left sensor
            right_pin: GPIO pin for right sensor
            debounce_time_ms: Time in milliseconds between readings
            confirm_readings: Number of consecutive readings to confirm state
        """
        self.left_pin = left_pin
        self.right_pin = right_pin
        self.debounce_time_ms = debounce_time_ms
        self.confirm_readings = confirm_readings
        
        # State tracking for hysteresis
        self._left_state = False  # Current confirmed state
        self._right_state = False
        self._left_readings = []  # Buffer of recent readings
        self._right_readings = []
        
        self._setup()
        print(f"  ✓ Obstacle sensors initialized (hysteresis: {confirm_readings} readings @ {debounce_time_ms}ms)")
    
    def _setup(self):
        """Configure GPIO pins"""
        GPIO.setup(self.left_pin, GPIO.IN)
        GPIO.setup(self.right_pin, GPIO.IN)
    
    def _read_raw_left(self) -> bool:
        """Read raw left sensor without hysteresis"""
        state = GPIO.input(self.left_pin)
        return state == 0  # Active LOW
    
    def _read_raw_right(self) -> bool:
        """Read raw right sensor without hysteresis"""
        state = GPIO.input(self.right_pin)
        return state == 0  # Active LOW
    
    def _update_state(self, readings_buffer: list, new_reading: bool, current_state: bool) -> bool:
        """
        Update state with hysteresis logic
        
        Args:
            readings_buffer: List of recent readings
            new_reading: New raw sensor reading
            current_state: Current confirmed state
            
        Returns:
            Updated confirmed state
        """
        # Add new reading to buffer
        readings_buffer.append(new_reading)
        
        # Keep buffer size limited
        if len(readings_buffer) > self.confirm_readings:
            readings_buffer.pop(0)
        
        # Need enough readings to make decision
        if len(readings_buffer) < self.confirm_readings:
            return current_state
        
        # Check if all recent readings agree
        if all(readings_buffer):
            # All readings say BLOCKED - confirm blocked
            return True
        elif not any(readings_buffer):
            # All readings say CLEAR - confirm clear
            return False
        else:
            # Mixed readings - maintain current state (hysteresis)
            return current_state
    
    def read_left(self) -> bool:
        """
        Read left sensor with hysteresis
        
        Returns:
            True if obstacle detected, False if clear
        """
        raw_reading = self._read_raw_left()
        self._left_state = self._update_state(self._left_readings, raw_reading, self._left_state)
        return self._left_state
    
    def read_right(self) -> bool:
        """
        Read right sensor with hysteresis
        
        Returns:
            True if obstacle detected, False if clear
        """
        raw_reading = self._read_raw_right()
        self._right_state = self._update_state(self._right_readings, raw_reading, self._right_state)
        return self._right_state
    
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
    
    def reset_hysteresis(self):
        """Reset hysteresis buffers (useful after manual intervention)"""
        self._left_readings.clear()
        self._right_readings.clear()
        # Keep current states but clear history
    
    def get_raw_readings(self) -> Tuple[bool, bool]:
        """
        Get raw sensor readings without hysteresis (for debugging)
        
        Returns:
            Tuple of (left_raw, right_raw)
        """
        return (self._read_raw_left(), self._read_raw_right())
    
    def cleanup(self):
        """Clean up resources"""
        pass

