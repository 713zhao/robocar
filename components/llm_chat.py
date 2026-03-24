import os
import tempfile
import time
from typing import Optional
import pygame
from gtts import gTTS
from openai import OpenAI

class LLMChat:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM Chat service with an OpenAI API key.
        If no api_key is provided, it relies on the OPENAI_API_KEY environment variable.
        """
        # Ensure pygame mixer is initialized for audio playback
        if not pygame.mixer.get_init():
            pygame.mixer.init()
            
        self.client = OpenAI(api_key=api_key)

    def close(self):
        """Release pygame mixer resources."""
        if pygame.mixer.get_init():
            pygame.mixer.quit()

    def generate_audio_response(self, prompt: str) -> str:
        """
        Generate a text response from OpenAI, convert to speech via gTTS, 
        and play the audio using pygame.mixer.
        
        Args:
            prompt (str): The input text to prompt the LLM.
            
        Returns:
            str: The generated text response from the LLM.
        """
        # 1. Generate text response from OpenAI
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful and concise AI assistant for a robot car."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=150
            )
            content = response.choices[0].message.content or ""
            reply_text = content.strip()
        except Exception as e:
            print(f"Error communicating with OpenAI: {e}")
            reply_text = "I'm sorry, I am having trouble connecting to my brain right now."
        
        if not reply_text:
            return ""

        # 2. Convert text to speech using gTTS
        tts = gTTS(text=reply_text, lang='en')
        
        # 3. Save to a temporary mp3 file
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as fp:
            temp_filepath = fp.name
            
        try:
            tts.save(temp_filepath)
            
            # 4. Play the audio using pygame.mixer
            pygame.mixer.music.load(temp_filepath)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
                
        finally:
            # Clean up the temporary file
            if pygame.mixer.get_init():
                try:
                    pygame.mixer.music.unload()
                except AttributeError:
                    # unload() might not be available in older pygame versions
                    pass
            
            if os.path.exists(temp_filepath):
                try:
                    os.remove(temp_filepath)
                except OSError as e:
                    print(f"Error removing temp file {temp_filepath}: {e}")
            
        return reply_text
