import os
import logging
import pyaudio
import pvporcupine
import speech_recognition as sr
from typing import Any

class VoiceController:
    def __init__(self, robot: Any) -> None:
        self.robot = robot
        self.enabled = True
        self.porcupine = None
        self.pa = None
        self.recognizer = None
        
        # Load Porcupine API key
        access_key = os.environ.get("PORCUPINE_ACCESS_KEY")
        if not access_key:
            logging.warning("PORCUPINE_ACCESS_KEY not found in environment. Voice control disabled.")
            self.enabled = False
            return
            
        try:
            # Initialize Porcupine wake word engine
            self.porcupine = pvporcupine.create(
                access_key=access_key,
                keywords=["porcupine"]
            )
            
            # Initialize PyAudio
            self.pa = pyaudio.PyAudio()
            
            # Initialize SpeechRecognition
            self.recognizer = sr.Recognizer()
            
        except Exception as e:
            logging.warning(f"No microphone found or PyAudio failed to initialize. Voice control disabled. Details: {e}")
            self.enabled = False
            if self.porcupine is not None:
                self.porcupine.delete()
                self.porcupine = None
