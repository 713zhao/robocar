#!/usr/bin/env python3
"""
LCD Display Module (I2C LCD1602 with PCF8574)
16x2 character display via I2C interface
"""

try:
    from smbus2 import SMBus
    I2C_AVAILABLE = True
except ImportError:
    I2C_AVAILABLE = False
    print("⚠️  smbus2 not available")

import time


class LCDDisplay:
    """I2C LCD1602 display controller"""
    
    # LCD Commands
    LCD_CLEAR = 0x01
    LCD_HOME = 0x02
    LCD_ENTRY_MODE = 0x04
    LCD_DISPLAY_CONTROL = 0x08
    LCD_FUNCTION_SET = 0x20
    LCD_SET_DDRAM = 0x80
    
    # Flags
    LCD_DISPLAY_ON = 0x04
    LCD_CURSOR_OFF = 0x00
    LCD_BLINK_OFF = 0x00
    LCD_2LINE = 0x08
    LCD_4BITMODE = 0x00
    LCD_BACKLIGHT = 0x08
    
    def __init__(self, address: int = 0x27, bus: int = 1):
        """
        Initialize LCD display
        
        Args:
            address: I2C address (0x27 or 0x3F typically)
            bus: I2C bus number (1 for Pi 4)
        """
        if not I2C_AVAILABLE:
            print("  ⚠️  I2C libraries not installed")
            self.bus = None
            return
        
        self.address = address
        self.bus_num = bus
        self.bus = None
        self.backlight_state = self.LCD_BACKLIGHT
        
        self._setup()
        print("  ✓ LCD display initialized")
    
    def _setup(self):
        """Initialize LCD in 4-bit mode"""
        try:
            self.bus = SMBus(self.bus_num)
            
            # Initialize display
            self._write_cmd(0x03)
            self._write_cmd(0x03)
            self._write_cmd(0x03)
            self._write_cmd(0x02)
            
            # Configure display
            self._write_cmd(self.LCD_FUNCTION_SET | self.LCD_2LINE | self.LCD_4BITMODE)
            self._write_cmd(self.LCD_DISPLAY_CONTROL | self.LCD_DISPLAY_ON | 
                           self.LCD_CURSOR_OFF | self.LCD_BLINK_OFF)
            self._write_cmd(self.LCD_CLEAR)
            self._write_cmd(self.LCD_ENTRY_MODE | 0x02)
            
            time.sleep(0.2)
            
        except Exception as e:
            print(f"  ⚠️  LCD setup failed: {e}")
            self.bus = None
    
    def _write_byte(self, data: int):
        """Write byte to I2C"""
        if self.bus:
            try:
                self.bus.write_byte(self.address, data | self.backlight_state)
            except:
                pass
    
    def _write_cmd(self, cmd: int):
        """Write command to LCD"""
        # High nibble
        self._write_byte((cmd & 0xF0) | 0x04)
        time.sleep(0.0001)
        self._write_byte((cmd & 0xF0) | 0x00)
        
        # Low nibble
        self._write_byte(((cmd << 4) & 0xF0) | 0x04)
        time.sleep(0.0001)
        self._write_byte(((cmd << 4) & 0xF0) | 0x00)
        
        time.sleep(0.001)
    
    def _write_data(self, data: int):
        """Write data to LCD"""
        # High nibble
        self._write_byte((data & 0xF0) | 0x05)
        time.sleep(0.0001)
        self._write_byte((data & 0xF0) | 0x01)
        
        # Low nibble
        self._write_byte(((data << 4) & 0xF0) | 0x05)
        time.sleep(0.0001)
        self._write_byte(((data << 4) & 0xF0) | 0x01)
        
        time.sleep(0.001)
    
    def clear(self):
        """Clear display"""
        if self.bus:
            self._write_cmd(self.LCD_CLEAR)
            time.sleep(0.002)
    
    def write(self, text: str, line: int = 1):
        """
        Write text to LCD
        
        Args:
            text: Text to display (max 16 chars)
            line: Line number (1 or 2)
        """
        if not self.bus:
            return
        
        # Set cursor position
        if line == 1:
            self._write_cmd(self.LCD_SET_DDRAM | 0x00)
        elif line == 2:
            self._write_cmd(self.LCD_SET_DDRAM | 0x40)
        
        # Write text (truncate to 16 chars)
        text = text[:16].ljust(16)
        for char in text:
            self._write_data(ord(char))
    
    def display_message(self, line1: str, line2: str = ""):
        """
        Display message on both lines
        
        Args:
            line1: Text for first line
            line2: Text for second line
        """
        self.clear()
        self.write(line1, 1)
        if line2:
            self.write(line2, 2)
    
    def backlight_on(self):
        """Turn backlight on"""
        self.backlight_state = self.LCD_BACKLIGHT
        self._write_byte(0)
    
    def backlight_off(self):
        """Turn backlight off"""
        self.backlight_state = 0x00
        self._write_byte(0)
    
    def cleanup(self):
        """Clean up resources"""
        if self.bus:
            self.clear()
            try:
                self.bus.close()
            except:
                pass
