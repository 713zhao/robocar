#!/usr/bin/env python3
"""
Hardware Connection Test Script
Tests each component to verify physical connections
Run this BEFORE running the full robot car program
"""

import sys
sys.path.insert(0, '/home/eric/makerobo_code')

import RPi.GPIO as GPIO
import time

def print_header(title):
    """Print formatted test section header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_gpio_setup():
    """Test GPIO initialization"""
    print_header("1. Testing GPIO Setup")
    try:
        GPIO.setmode(GPIO.BCM)
        GPIO.setwarnings(False)
        print("✅ GPIO setup successful")
        print(f"   GPIO mode: BCM (Broadcom)")
        return True
    except Exception as e:
        print(f"❌ GPIO setup failed: {e}")
        return False

def test_motor_controller():
    """Test motor controller without running motors"""
    print_header("2. Testing Motor Controller Pins")
    try:
        from components.motor_controller import MotorController
        
        print("⚙️  Initializing motor controller...")
        print("   (Motors will NOT move, just testing pin setup)")
        
        motors = MotorController()
        print("✅ Motor controller initialized")
        print(f"   Left motor pins: Forward={motors.left_forward_pin}, Backward={motors.left_backward_pin}")
        print(f"   Right motor pins: Forward={motors.right_forward_pin}, Backward={motors.right_backward_pin}")
        print(f"   PWM enabled on pins: {motors.left_enable_pin}, {motors.right_enable_pin}")
        
        motors.cleanup()
        print("✅ Motor controller test passed")
        return True
    except Exception as e:
        print(f"❌ Motor controller test failed: {e}")
        return False

def test_ultrasonic_sensor():
    """Test ultrasonic sensor"""
    print_header("3. Testing Ultrasonic Sensor (HC-SR04)")
    try:
        from components.ultrasonic_sensor import UltrasonicSensor
        
        print("📡 Initializing ultrasonic sensor...")
        sensor = UltrasonicSensor(trigger_pin=20, echo_pin=21)
        print("✅ Ultrasonic sensor initialized")
        
        print("\n🔍 Taking 5 distance measurements...")
        print("   (Place an object 10-50cm in front of sensor)")
        
        successful_reads = 0
        for i in range(5):
            distance = sensor.get_distance()
            if distance is not None:
                print(f"   Reading {i+1}: {distance:.1f} cm ✓")
                successful_reads += 1
            else:
                print(f"   Reading {i+1}: No valid reading ✗")
            time.sleep(0.5)
        
        sensor.cleanup()
        
        if successful_reads >= 3:
            print(f"\n✅ Ultrasonic sensor test passed ({successful_reads}/5 successful)")
            return True
        else:
            print(f"\n⚠️  Ultrasonic sensor test partial ({successful_reads}/5 successful)")
            print("   Check sensor connections if readings are inconsistent")
            return False
            
    except Exception as e:
        print(f"❌ Ultrasonic sensor test failed: {e}")
        return False

def test_buzzer():
    """Test buzzer"""
    print_header("4. Testing Buzzer")
    try:
        from components.buzzer import Buzzer
        
        print("🔊 Initializing buzzer...")
        buzzer = Buzzer(pin=26)
        print("✅ Buzzer initialized")
        
        print("\n🎵 Testing beep (you should hear 3 short beeps)...")
        for i in range(3):
            print(f"   Beep {i+1}...")
            buzzer.beep(0.1)
            time.sleep(0.2)
        
        buzzer.cleanup()
        print("✅ Buzzer test passed")
        return True
        
    except Exception as e:
        print(f"❌ Buzzer test failed: {e}")
        return False

def test_camera():
    """Test camera"""
    print_header("5. Testing Pi Camera (Optional)")
    try:
        from components.camera import Camera
        
        print("📷 Initializing camera...")
        camera = Camera(resolution=(640, 480))
        
        if camera.camera is None:
            print("⚠️  Camera not available or not connected")
            return False
        
        print("✅ Camera initialized")
        print("   Resolution: 640x480")
        
        print("\n📸 Capturing test frame...")
        frame = camera.capture_frame()
        
        if frame is not None:
            print(f"✅ Frame captured successfully")
            print(f"   Frame shape: {frame.shape}")
            
            # Try to save test image
            camera.save_image(frame, "test_camera.jpg")
            print("✅ Test image saved as 'test_camera.jpg'")
        else:
            print("❌ Failed to capture frame")
            camera.cleanup()
            return False
        
        camera.cleanup()
        print("✅ Camera test passed")
        return True
        
    except Exception as e:
        print(f"⚠️  Camera test skipped: {e}")
        print("   (Camera is optional - ignore if not using)")
        return None  # Optional, not a failure

def test_lcd_display():
    """Test LCD display"""
    print_header("6. Testing I2C LCD Display (Optional)")
    try:
        from components.lcd_display import LCDDisplay
        
        print("📺 Scanning for I2C devices...")
        import subprocess
        result = subprocess.run(['sudo', 'i2cdetect', '-y', '1'], 
                              capture_output=True, text=True)
        print(result.stdout)
        
        print("📺 Initializing LCD display...")
        print("   Trying address 0x27...")
        lcd = LCDDisplay(address=0x27)
        
        if lcd.bus is None:
            print("⚠️  LCD not found at 0x27, trying 0x3F...")
            lcd.cleanup()
            lcd = LCDDisplay(address=0x3F)
        
        if lcd.bus is None:
            print("⚠️  LCD display not found")
            print("   (LCD is optional - ignore if not using)")
            return None
        
        print("✅ LCD display initialized")
        
        print("\n📝 Writing test message to LCD...")
        lcd.display_message("Hardware Test", "LCD Working!")
        print("   Check LCD display - should show:")
        print("   Line 1: 'Hardware Test'")
        print("   Line 2: 'LCD Working!'")
        
        time.sleep(2)
        lcd.clear()
        lcd.cleanup()
        
        print("✅ LCD display test passed")
        return True
        
    except Exception as e:
        print(f"⚠️  LCD test skipped: {e}")
        print("   (LCD is optional - ignore if not using)")
        return None

def test_dht11_sensor():
    """Test DHT11 sensor"""
    print_header("7. Testing DHT11 Sensor (Optional)")
    try:
        from components.dht11_sensor import DHT11Sensor
        
        print("🌡️  Initializing DHT11 sensor...")
        dht = DHT11Sensor(pin=4)
        
        if dht.sensor is None:
            print("⚠️  DHT11 sensor not available")
            print("   (DHT11 is optional - ignore if not using)")
            return None
        
        print("✅ DHT11 sensor initialized")
        
        print("\n🔍 Taking 3 temperature/humidity readings...")
        print("   (DHT11 can be slow, please wait...)")
        
        successful_reads = 0
        for i in range(3):
            temp, humidity = dht.read()
            if temp is not None:
                print(f"   Reading {i+1}: {temp}°C, {humidity}% RH ✓")
                successful_reads += 1
            else:
                print(f"   Reading {i+1}: No valid reading ✗")
            time.sleep(2)  # DHT11 needs time between reads
        
        dht.cleanup()
        
        if successful_reads >= 1:
            print(f"\n✅ DHT11 sensor test passed ({successful_reads}/3 successful)")
            return True
        else:
            print("\n⚠️  DHT11 sensor test failed - no successful readings")
            print("   Check sensor connections")
            return False
            
    except Exception as e:
        print(f"⚠️  DHT11 test skipped: {e}")
        print("   (DHT11 is optional - ignore if not using)")
        return None

def main():
    """Run all hardware tests"""
    print("\n" + "🔧" * 30)
    print("  ROBOT CAR HARDWARE CONNECTION TEST")
    print("🔧" * 30)
    print("\nThis script will test each component's connection.")
    print("Make sure all hardware is connected before proceeding.")
    print("\nPress Ctrl+C at any time to stop.\n")
    
    try:
        input("Press ENTER to start tests...")
    except KeyboardInterrupt:
        print("\n\n⚠️  Test cancelled")
        return
    
    results = {}
    
    try:
        # Core tests (required)
        results['GPIO'] = test_gpio_setup()
        results['Motors'] = test_motor_controller()
        results['Ultrasonic'] = test_ultrasonic_sensor()
        results['Buzzer'] = test_buzzer()
        
        # Optional tests
        results['Camera'] = test_camera()
        results['LCD'] = test_lcd_display()
        results['DHT11'] = test_dht11_sensor()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        try:
            GPIO.cleanup()
        except:
            pass
    
    # Print summary
    print("\n" + "=" * 60)
    print("  TEST SUMMARY")
    print("=" * 60)
    
    for component, result in results.items():
        if result is True:
            status = "✅ PASSED"
        elif result is False:
            status = "❌ FAILED"
        elif result is None:
            status = "⚠️  SKIPPED (Optional)"
        else:
            status = "❓ UNKNOWN"
        
        print(f"  {component:15} : {status}")
    
    # Determine if robot is ready
    required_components = ['GPIO', 'Motors', 'Ultrasonic', 'Buzzer']
    required_passed = all(results.get(c, False) for c in required_components)
    
    print("\n" + "=" * 60)
    if required_passed:
        print("  🎉 ALL REQUIRED COMPONENTS WORKING!")
        print("  ✅ Robot car is ready to use")
        print("\n  Next step: python3 robot_car_oop.py")
    else:
        print("  ⚠️  SOME REQUIRED COMPONENTS FAILED")
        print("  Please check connections and try again")
        print("\n  Required: GPIO, Motors, Ultrasonic, Buzzer")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    main()
