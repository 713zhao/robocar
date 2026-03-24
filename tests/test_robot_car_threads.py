import sys
import os
import threading
import time
import pytest
from unittest.mock import MagicMock, patch

# Ensure we import from the local worktree, not the global root
sys.path.insert(0, os.path.abspath('.'))

# Mock hardware dependencies before importing robot_car_oop
sys.modules['RPi'] = MagicMock()
sys.modules['RPi.GPIO'] = MagicMock()
sys.modules['smbus2'] = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['pyaudio'] = MagicMock()

# Now it is safe to import RobotCar
from robot_car_oop import RobotCar

@pytest.fixture
def mocked_robot():
    """Create a RobotCar instance with mocked hardware components."""
    # Patch all the component classes so they don't try to initialize hardware
    with patch('robot_car_oop.MotorController'), \
         patch('robot_car_oop.UltrasonicSensor'), \
         patch('robot_car_oop.Buzzer'), \
         patch('robot_car_oop.Camera'), \
         patch('robot_car_oop.LCDDisplay'), \
         patch('robot_car_oop.DHT11Sensor'):
        
        # Initialize
        robot = RobotCar()
        
        # Ensure we have our stop event available for testing
        if not hasattr(robot, '_stop_event'):
            pytest.fail("RobotCar must have a '_stop_event' threading.Event attribute initialized.")
        
        yield robot

def test_forward_with_duration_interrupted_by_event(mocked_robot):
    """Test that a blocking forward() call returns early when _stop_event is set."""
    
    # We will call forward(duration=5.0) in a separate thread,
    # and then set the event from the main thread after a short delay.
    
    start_time = time.time()
    
    def run_forward():
        # Call the method we are testing
        mocked_robot.forward(duration=5.0)
        
    t = threading.Thread(target=run_forward)
    t.start()
    
    # Give the thread a moment to start and enter the wait
    time.sleep(0.1)
    
    # Signal the event to interrupt the wait
    mocked_robot._stop_event.set()
    
    # Wait for the thread to finish. If the event works, it should finish immediately.
    t.join(timeout=1.0)
    
    elapsed = time.time() - start_time
    
    # Assert thread is dead (meaning it returned early)
    assert not t.is_alive(), "forward() did not return early when _stop_event was set!"
    # Assert elapsed time is significantly less than 5 seconds
    assert elapsed < 2.0, f"forward() took {elapsed}s, meaning it probably ignored the event."

def test_continuous_mode_interrupted_by_event(mocked_robot):
    """Test that continuous loops like patrol_mode exit when _stop_event is set."""
    
    # Mock some methods to prevent exceptions inside the loop
    mocked_robot.get_distance = MagicMock(return_value=100.0)
    mocked_robot.motors = MagicMock()
    mocked_robot.forward = MagicMock()
    mocked_robot.turn_right = MagicMock()
    
    start_time = time.time()
    
    def run_patrol():
        # patrol_mode normally loops for duration=30s
        mocked_robot.patrol_mode(duration=30.0)
        
    t = threading.Thread(target=run_patrol)
    t.start()
    
    # Give the thread a moment to start its loop
    time.sleep(0.2)
    
    # Signal the event to interrupt the loop
    mocked_robot._stop_event.set()
    
    # Wait for the thread to finish.
    t.join(timeout=2.0)
    
    elapsed = time.time() - start_time
    
    assert not t.is_alive(), "patrol_mode() did not exit when _stop_event was set!"
    assert elapsed < 5.0, f"patrol_mode() took {elapsed}s, ignoring the event."
