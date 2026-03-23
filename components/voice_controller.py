import os
import logging
import pyaudio
import pvporcupine
import speech_recognition as sr
from typing import Any
from components.llm_chat import LLMChat

class VoiceController:
    def __init__(self, robot: Any) -> None:
        self.robot = robot
        self.enabled = True
        self.porcupine = None
        self.pa = None
        self.recognizer = None
        self.llm = None
        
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

    def _parse_and_execute(self, text: str) -> None:
        if not text:
            return
            
        t = text.lower()
        if "forward" in t:
            self.robot.forward(duration=2)
        elif "back" in t or "backward" in t:
            self.robot.backward(duration=2)
        elif "left" in t:
            self.robot.turn_left(duration=1)
        elif "right" in t:
            self.robot.turn_right(duration=1)
        elif "stop" in t or "halt" in t:
            self.robot.stop()
        elif "status" in t:
            self.robot.display_status()
        elif "distance" in t or "how far" in t:
            dist = self.robot.get_distance()
            print(f"Distance: {dist} cm")
        elif "temperature" in t:
            temp, hum = self.robot.get_temperature_humidity()
            print(f"Temperature: {temp}°C, Humidity: {hum}%")
        elif "patrol" in t:
            self.robot.patrol_mode(duration=30)
        elif "avoid" in t or "obstacle" in t:
            self.robot.obstacle_avoidance(duration=30)
        else:
            if self.llm is None:
                try:
                    self.llm = LLMChat()
                except Exception as e:
                    logging.error(f"Failed to initialize LLMChat: {e}")
                    return
            self.llm.generate_audio_response(text)

