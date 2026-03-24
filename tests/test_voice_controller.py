import pytest
import os
from unittest.mock import patch, MagicMock

import components.voice_controller
from components.voice_controller import VoiceController

@pytest.fixture
def mock_dependencies():
    with patch.dict(os.environ, {"PORCUPINE_ACCESS_KEY": "test_key_123"}), \
         patch("components.voice_controller.pvporcupine.create") as mock_porcupine_create, \
         patch("components.voice_controller.pyaudio.PyAudio") as mock_pyaudio, \
         patch("components.voice_controller.sr.Recognizer") as mock_recognizer:
        
        # Setup mocks
        mock_porcupine = MagicMock()
        mock_porcupine_create.return_value = mock_porcupine
        
        yield {
            "porcupine_create": mock_porcupine_create,
            "pyaudio": mock_pyaudio,
            "recognizer": mock_recognizer
        }

def test_voice_controller_initialization_success(mock_dependencies):
    """Test successful initialization of VoiceController."""
    mock_robot = MagicMock()
    
    # Initialize
    controller = VoiceController(robot=mock_robot)
    
    # Verify robot reference is stored
    assert controller.robot == mock_robot
    
    # Verify Porcupine was created with the env var key and "porcupine" keyword
    mock_dependencies["porcupine_create"].assert_called_once_with(
        access_key="test_key_123",
        keywords=["porcupine"]
    )
    
    # Verify PyAudio and Recognizer were initialized
    mock_dependencies["pyaudio"].assert_called_once()
    mock_dependencies["recognizer"].assert_called_once()
    
    # Verify enabled flag
    assert controller.enabled is True

@patch("components.voice_controller.logging")
def test_voice_controller_pyaudio_failure(mock_logging, mock_dependencies):
    """Test initialization when PyAudio fails (no microphone)."""
    mock_robot = MagicMock()
    
    # Make PyAudio raise an exception (e.g. no audio devices found)
    mock_dependencies["pyaudio"].side_effect = Exception("No Default Input Device Available")
    
    # Initialize
    controller = VoiceController(robot=mock_robot)
    
    # Verify it gracefully disables itself
    assert controller.enabled is False
    
    # Verify appropriate logging occurred
    mock_logging.warning.assert_called_with("No microphone found or PyAudio failed to initialize. Voice control disabled. Details: No Default Input Device Available")
    
    # Verify porcupine is cleaned up and deleted to prevent resource leak
    mock_porcupine = mock_dependencies["porcupine_create"].return_value
    mock_porcupine.delete.assert_called_once()
    assert controller.porcupine is None

@patch("components.voice_controller.logging")
def test_voice_controller_missing_env_var(mock_logging):
    """Test initialization when PORCUPINE_ACCESS_KEY is missing."""
    mock_robot = MagicMock()
    
    # Ensure the environment variable is not set
    with patch.dict(os.environ):
        if "PORCUPINE_ACCESS_KEY" in os.environ:
            del os.environ["PORCUPINE_ACCESS_KEY"]
            
        controller = VoiceController(robot=mock_robot)
        
    # Verify it gracefully disables itself
    assert controller.enabled is False
    
    # Verify appropriate logging occurred
    mock_logging.warning.assert_called_with("PORCUPINE_ACCESS_KEY not found in environment. Voice control disabled.")

@patch("components.voice_controller.LLMChat")
def test_parse_and_execute_forward(mock_llm_chat, mock_dependencies):
    """Test that 'move forward' triggers the forward action."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    
    controller._parse_and_execute("move forward please")
    
    mock_robot.forward.assert_called_once_with(duration=2)
    mock_llm_chat.assert_not_called()

@patch("components.voice_controller.LLMChat")
def test_parse_and_execute_unknown_text(mock_llm_chat, mock_dependencies):
    """Test that unknown text falls back to the LLMChat module."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    
    mock_llm_instance = MagicMock()
    mock_llm_chat.return_value = mock_llm_instance
    
    controller._parse_and_execute("tell me a joke")
    
    mock_robot.forward.assert_not_called()
    mock_robot.backward.assert_not_called()
    mock_robot.stop.assert_not_called()
    
    mock_llm_chat.assert_called_once()
    mock_llm_instance.generate_audio_response.assert_called_once_with("tell me a joke")

@patch("components.voice_controller.LLMChat")
def test_parse_and_execute_other_commands(mock_llm_chat, mock_dependencies):
    """Test other voice commands routing correctly."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    
    mock_robot.get_distance.return_value = 10.0
    mock_robot.get_temperature_humidity.return_value = (25.0, 60.0)

    # Dictionary of commands and the method that should be called on the mock robot
    commands = [
        ("go back", mock_robot.backward, {"duration": 2}),
        ("turn left", mock_robot.turn_left, {"duration": 1}),
        ("turn right", mock_robot.turn_right, {"duration": 1}),
        ("halt now", mock_robot.stop, {}),
        ("status report", mock_robot.display_status, {}),
        ("how far is the wall", mock_robot.get_distance, {}),
        ("what is the temperature", mock_robot.get_temperature_humidity, {}),
        ("start patrol", mock_robot.patrol_mode, {"duration": 30}),
        ("avoid obstacles", mock_robot.obstacle_avoidance, {"duration": 30}),
    ]

    for cmd, mock_method, kwargs in commands:
        controller._parse_and_execute(cmd)
        if kwargs:
            mock_method.assert_called_with(**kwargs)
        else:
            mock_method.assert_called()
    mock_llm_chat.assert_not_called()

@patch("components.voice_controller.threading.Thread")
def test_voice_controller_start_stop(mock_thread, mock_dependencies):
    """Test start() spins up a thread and stop() cleanly shuts down resources."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    
    # Test start
    controller.start()
    assert controller._running is True
    mock_thread.assert_called_once_with(target=controller._listen_loop, daemon=True)
    mock_thread.return_value.start.assert_called_once()
    assert controller._thread == mock_thread.return_value
    
    # Test stop
    controller.stop()
    assert controller._running is False
    mock_thread.return_value.join.assert_called_once()
    
    # Verify cleanup
    mock_porcupine = mock_dependencies["porcupine_create"].return_value
    mock_porcupine.delete.assert_called()
    assert controller.porcupine is None
    
    mock_pyaudio_instance = mock_dependencies["pyaudio"].return_value
    mock_pyaudio_instance.terminate.assert_called()
    assert controller.pa is None


@patch("components.voice_controller.sr.Microphone")
def test_listen_loop_trigger(mock_microphone, mock_dependencies):
    """Test the _listen_loop successfully triggering and executing a command."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    controller._running = True

    # Setup PyAudio stream mock
    mock_stream = MagicMock()
    # Provide a dummy 512-frame chunk of 16-bit zeros
    mock_stream.read.return_value = b'\x00\x00' * 512
    controller.pa = mock_dependencies["pyaudio"].return_value
    controller.pa.open.return_value = mock_stream

    # Setup Porcupine mock
    mock_porcupine = mock_dependencies["porcupine_create"].return_value
    mock_porcupine.frame_length = 512
    # Trigger on the first process call
    mock_porcupine.process.return_value = 0

    # Setup Recognizer mock
    controller.recognizer = mock_dependencies["recognizer"].return_value
    mock_audio = MagicMock()
    controller.recognizer.listen.return_value = mock_audio
    controller.recognizer.recognize_google.return_value = "move forward"

    # We need to stop the loop after it processes the command.
    # We can do this by hooking into the robot's forward method, which will be called
    def side_effect_stop_loop(*args, **kwargs):
        controller._running = False

    mock_robot.forward.side_effect = side_effect_stop_loop

    # Run the loop directly
    controller._listen_loop()

    # Asserts
    # Stream should be opened, read, and closed
    controller.pa.open.assert_called_once()
    mock_stream.read.assert_called_once()
    mock_stream.close.assert_called()

    # Robot stop and buzzer should be called on trigger
    mock_robot.stop.assert_called()
    if hasattr(mock_robot, 'buzzer'):
        mock_robot.buzzer.beep.assert_called_with(0.1)

    # Microphone and Recognizer should be used
    mock_microphone.assert_called_once()
    mock_source = mock_microphone.return_value.__enter__.return_value
    controller.recognizer.listen.assert_called_once_with(mock_source, timeout=3)
    controller.recognizer.recognize_google.assert_called_once_with(mock_audio)

    # Robot forward should be executed
    mock_robot.forward.assert_called_once_with(duration=2)

@patch("components.voice_controller.sr.Microphone")
def test_listen_loop_speech_error(mock_microphone, mock_dependencies):
    """Test the _listen_loop handling a speech recognition error."""
    mock_robot = MagicMock()
    # Add a buzzer to mock_robot
    mock_robot.buzzer = MagicMock()
    
    controller = VoiceController(robot=mock_robot)
    controller._running = True

    # Setup PyAudio stream mock
    mock_stream = MagicMock()
    mock_stream.read.return_value = b'\x00\x00' * 512
    controller.pa = mock_dependencies["pyaudio"].return_value
    controller.pa.open.return_value = mock_stream

    # Setup Porcupine mock
    mock_porcupine = mock_dependencies["porcupine_create"].return_value
    mock_porcupine.frame_length = 512
    mock_porcupine.process.return_value = 0

    # Setup Recognizer mock
    import speech_recognition as sr
    controller.recognizer = mock_dependencies["recognizer"].return_value
    # Make listen raise WaitTimeoutError to test our new try/except scope
    controller.recognizer.listen.side_effect = sr.WaitTimeoutError("Timeout")

    # Stop the loop after buzzer beep is called
    def side_effect_beep(*args, **kwargs):
        if args[0] == 0.5: # The error beep
            controller._running = False

    mock_robot.buzzer.beep.side_effect = side_effect_beep

    # Run the loop directly
    controller._listen_loop()

    # Asserts
    # Should trigger failure beep 0.5
    mock_robot.buzzer.beep.assert_any_call(0.5)

@patch("components.voice_controller.sr.Microphone")
def test_listen_loop_stream_exception(mock_microphone, mock_dependencies):
    """Test that stream is closed if an exception occurs during stream.read."""
    mock_robot = MagicMock()
    controller = VoiceController(robot=mock_robot)
    controller._running = True

    # Setup PyAudio stream mock
    mock_stream = MagicMock()
    # Make stream.read raise an exception
    mock_stream.read.side_effect = IOError("Input overflow")
    controller.pa = mock_dependencies["pyaudio"].return_value
    controller.pa.open.return_value = mock_stream
    
    # We need to stop the outer loop after the error is logged and caught
    def side_effect_log(*args, **kwargs):
        controller._running = False
        
    with patch("components.voice_controller.logging.error") as mock_log:
        mock_log.side_effect = side_effect_log
        with patch("time.sleep"):  # Just stub sleep so test doesn't actually wait 1s
            controller._listen_loop()

    # Asserts
    controller.pa.open.assert_called_once()
    mock_stream.read.assert_called_once()
    # Stream MUST be closed despite the exception
    mock_stream.close.assert_called_once()

