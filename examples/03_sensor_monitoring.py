#!/usr/bin/env python3
"""
Sensor Monitoring Example
Demonstrates reading from multiple sensors
"""

from robot_car_oop import RobotCar
import time

def main():
    print("=" * 60)
    print("  Sensor Monitoring Example")
    print("=" * 60)
    
    # Initialize robot with all sensors
    robot = RobotCar(enable_camera=False, enable_lcd=True, enable_dht=True)
    
    try:
        print("\n📡 Reading sensors every 2 seconds...")
        print("Press Ctrl+C to stop\n")
        
        for i in range(30):  # Read 30 times
            print(f"\n--- Reading {i+1} ---")
            
            # Get distance
            distance = robot.get_distance()
            if distance:
                print(f"📏 Distance: {distance:.1f} cm")
            else:
                print("📏 Distance: No reading")
            
            # Get temperature and humidity
            temp, humidity = robot.get_temperature_humidity()
            if temp is not None:
                print(f"🌡️  Temperature: {temp}°C")
                print(f"💧 Humidity: {humidity}%")
            else:
                print("🌡️  Temperature/Humidity: No reading")
            
            # Update LCD display
            if robot.lcd:
                lcd_line1 = f"D:{distance:.0f} T:{temp}C" if (distance and temp) else "Reading..."
                lcd_line2 = f"H:{humidity}%" if humidity else ""
                robot.lcd.display_message(lcd_line1, lcd_line2)
            
            # Alert if obstacle too close
            if distance and distance < 15:
                print("⚠️  WARNING: Obstacle too close!")
                robot.buzzer.beep(0.1)
            
            time.sleep(2)
        
        print("\n✅ Monitoring complete!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
    
    finally:
        robot.cleanup()
        print("\n👋 Done!\n")

if __name__ == "__main__":
    main()
