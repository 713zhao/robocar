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
