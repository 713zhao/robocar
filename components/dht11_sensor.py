#!/usr/bin/env python3
"""
DHT11 Temperature & Humidity Sensor Module
Digital temperature and humidity sensor
"""

try:
    import adafruit_dht
    import board
    DHT_AVAILABLE = True
except ImportError:
    DHT_AVAILABLE = False
    print("⚠️  adafruit_dht not available")


class DHT11Sensor:
    """DHT11 temperature and humidity sensor"""
    
    def __init__(self, pin: int = 4):
        """
        Initialize DHT11 sensor
        
        Args:
            pin: GPIO pin number (BCM mode)
        """
        if not DHT_AVAILABLE:
            print("  ⚠️  DHT11 library not installed")
            self.sensor = None
            return
        
        self.pin = pin
        self.sensor = None
        self._setup()
        print("  ✓ DHT11 sensor initialized")
    
    def _setup(self):
        """Initialize sensor"""
        try:
            # Map BCM pin to board pin
            pin_map = {
                4: board.D4,
                17: board.D17,
                18: board.D18,
                27: board.D27,
                22: board.D22,
                23: board.D23,
                24: board.D24,
            }
            
            board_pin = pin_map.get(self.pin)
            if board_pin:
                self.sensor = adafruit_dht.DHT11(board_pin)
            else:
                print(f"  ⚠️  Pin {self.pin} not supported")
                
        except Exception as e:
            print(f"  ⚠️  DHT11 setup failed: {e}")
            self.sensor = None
    
    def read(self) -> tuple:
        """
        Read temperature and humidity
        
        Returns:
            (temperature_c, humidity_percent) tuple, or (None, None) if failed
        """
        if not self.sensor:
            return (None, None)
        
        try:
            temperature = self.sensor.temperature
            humidity = self.sensor.humidity
            return (temperature, humidity)
        except RuntimeError as e:
            # DHT sensors can be flaky, retry is common
            return (None, None)
        except Exception as e:
            print(f"⚠️  DHT11 read error: {e}")
            return (None, None)
    
    def get_temperature(self) -> float:
        """Get temperature in Celsius"""
        temp, _ = self.read()
        return temp
    
    def get_humidity(self) -> float:
        """Get humidity percentage"""
        _, humidity = self.read()
        return humidity
    
    def cleanup(self):
        """Clean up resources"""
        if self.sensor:
            try:
                self.sensor.exit()
            except:
                pass
