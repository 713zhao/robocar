import os
import logging
import pyaudio
import pvporcupine
import speech_recognition as sr
from typing import Any
import threading
from components.llm_chat import LLMChat

class VoiceController:
    def __init__(self, robot: Any) -> None:
        self.robot = robot
        self.enabled = True
        self.porcupine = None
        self.pa = None
        self.recognizer = None
        self.llm = None
        self._running = False
        self._thread = None
        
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

    def start(self):
        if not self.enabled:
            return
        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread is not None:
            self._thread.join()
        if self.porcupine is not None:
            self.porcupine.delete()
            self.porcupine = None
        if self.pa is not None:
            self.pa.terminate()
            self.pa = None

    def _listen_loop(self):
        while self._running:
            try:
                # Open stream for Porcupine
                stream = self.pa.open(
                    rate=self.porcupine.sample_rate,
                    channels=1,
                    format=pyaudio.paInt16,
                    input=True,
                    frames_per_buffer=self.porcupine.frame_length
                )
                
                trigger = False
                try:
                    while self._running:
                        pcm = stream.read(self.porcupine.frame_length, exception_on_overflow=False)
                        import struct
                        pcm_unpacked = struct.unpack_from("h" * self.porcupine.frame_length, pcm)
                        keyword_index = self.porcupine.process(pcm_unpacked)
                        
                        if keyword_index >= 0:
                            trigger = True
                            
                            if hasattr(self.robot, '_stop_event') and self.robot._stop_event is not None:
                                self.robot._stop_event.set()
                            self.robot.stop()
                            if hasattr(self.robot, 'buzzer') and self.robot.buzzer is not None:
                                self.robot.buzzer.beep(0.1)
                                
                            break
                finally:
                    try:
                        if not stream.is_stopped():
                            stream.stop_stream()
                        stream.close()
                    except Exception:
                        pass
                        
                if not self._running:
                    break
                    
                if trigger:
                    try:
                        with sr.Microphone() as source:
                            audio = self.recognizer.listen(source, timeout=3)
                            
                        text = self.recognizer.recognize_google(audio)
                        self._parse_and_execute(text)
                    except (sr.WaitTimeoutError, sr.RequestError, sr.UnknownValueError, Exception) as e:
                        if hasattr(self.robot, 'buzzer') and self.robot.buzzer is not None:
                            self.robot.buzzer.beep(0.5)
            except Exception as e:
                logging.error(f"Voice control loop error: {e}")
                import time
                time.sleep(1)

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

