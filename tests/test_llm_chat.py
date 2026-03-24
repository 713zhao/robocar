import os
import pytest
from unittest.mock import patch, MagicMock
from components.llm_chat import LLMChat

@pytest.fixture
def mock_openai():
    with patch("components.llm_chat.OpenAI") as mock:
        yield mock

@pytest.fixture
def mock_gtts():
    with patch("components.llm_chat.gTTS") as mock:
        yield mock

@pytest.fixture
def mock_pygame_mixer():
    with patch("components.llm_chat.pygame.mixer") as mock:
        yield mock

def test_generate_audio_response(mock_openai, mock_gtts, mock_pygame_mixer):
    # Setup mocks
    # 1. Mock OpenAI response
    mock_client_instance = MagicMock()
    mock_openai.return_value = mock_client_instance
    mock_chat_completion = MagicMock()
    mock_chat_completion.choices[0].message.content = "Hello, this is a test response."
    mock_client_instance.chat.completions.create.return_value = mock_chat_completion

    # 2. Mock gTTS response
    mock_gtts_instance = MagicMock()
    mock_gtts.return_value = mock_gtts_instance
    
    # Mock pygame getting busy to prevent infinite loop
    mock_pygame_mixer.music.get_busy.side_effect = [True, False]
    
    # 3. Initialize LLMChat
    # first call in __init__ returns False, subsequent calls return True
    mock_pygame_mixer.get_init.side_effect = [False, True, True]
    chat = LLMChat(api_key="test-api-key")
    
    # 4. Call generate_audio_response
    with patch("components.llm_chat.os.remove") as mock_remove, \
         patch("components.llm_chat.os.path.exists", return_value=True):
        response_text = chat.generate_audio_response("Say hello")
    
    # Assertions
    # 1. OpenAI client should be initialized with the provided API key
    mock_openai.assert_called_once_with(api_key="test-api-key")
    
    # 2. The chat completion endpoint should be called with the prompt
    mock_client_instance.chat.completions.create.assert_called_once()
    call_args = mock_client_instance.chat.completions.create.call_args[1]
    assert call_args["messages"][-1]["content"] == "Say hello"
    
    # 3. It should return the response text
    assert response_text == "Hello, this is a test response."
    
    # 4. gTTS should be called with the response text
    mock_gtts.assert_called_once_with(text="Hello, this is a test response.", lang='en')
    
    # 5. gTTS output should be saved
    mock_gtts_instance.save.assert_called_once()
    saved_filepath = mock_gtts_instance.save.call_args[0][0]
    assert saved_filepath.endswith(".mp3")
    
    # 6. pygame.mixer should be initialized
    mock_pygame_mixer.init.assert_called_once()
    
    # 7. pygame.mixer.music should be loaded and played
    mock_pygame_mixer.music.load.assert_called_once_with(saved_filepath)
    mock_pygame_mixer.music.play.assert_called_once()
    
    # 8. Cleanup should be performed
    mock_pygame_mixer.music.unload.assert_called_once()
    mock_remove.assert_called_once_with(saved_filepath)

def test_generate_audio_response_api_error(mock_openai, mock_gtts, mock_pygame_mixer):
    mock_client_instance = MagicMock()
    mock_openai.return_value = mock_client_instance
    mock_client_instance.chat.completions.create.side_effect = Exception("API connection error")

    mock_gtts_instance = MagicMock()
    mock_gtts.return_value = mock_gtts_instance
    
    mock_pygame_mixer.music.get_busy.return_value = False
    mock_pygame_mixer.get_init.return_value = True

    chat = LLMChat(api_key="test-api-key")

    with patch("components.llm_chat.os.remove") as mock_remove, \
         patch("components.llm_chat.os.path.exists", return_value=True):
        response_text = chat.generate_audio_response("Say hello")

    # It should not crash, and should return the fallback message
    assert response_text == "I'm sorry, I am having trouble connecting to my brain right now."
    mock_gtts.assert_called_once_with(text=response_text, lang='en')
    
    # Ensure cleanup is still performed
    saved_filepath = mock_gtts_instance.save.call_args[0][0]
    mock_remove.assert_called_once_with(saved_filepath)

def test_close(mock_openai, mock_pygame_mixer):
    mock_pygame_mixer.get_init.return_value = True
    chat = LLMChat(api_key="test-api-key")
    chat.close()
    mock_pygame_mixer.quit.assert_called_once()
