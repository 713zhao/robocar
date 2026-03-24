# Voice Control Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement a hybrid offline/online voice control system with LLM chat fallback for the Raspberry Pi 4 Robot Car.

**Architecture:** A background thread running `pvporcupine` for offline wake-word detection, which hands off audio to Google Speech Recognition for STT. Commands are parsed and executed on the `RobotCar` instance. Unknown commands are routed to OpenAI's API for conversational response, synthesized via `gTTS`, and played via `pygame`.

**Tech Stack:** Python 3, PyAudio, Picovoice Porcupine, SpeechRecognition, OpenAI API, gTTS, pygame, python-dotenv.

---

### Task 1: Environment & Dependencies Setup

**Files:**
- Create: `.env.example`
- Create: `tests/test_voice_deps.py`
- Modify: `requirements.txt`
- Modify: `setup_pi4.sh` (or create a new `setup_voice.sh` if it doesn't exist)

- [ ] **Step 1: Write the dependency test**
Create `tests/test_voice_deps.py` to assert that all new libraries can be imported successfully.
```python
def test_voice_imports():
    import pvporcupine
    import speech_recognition
    import pyaudio
    import openai
    import gtts
    import pygame
    import dotenv
    assert True
```

- [ ] **Step 2: Run test to verify it fails**
Run: `pytest tests/test_voice_deps.py`
Expected: FAIL with `ModuleNotFoundError` for missing libraries.

- [ ] **Step 3: Update requirements and .env**
Update `requirements.txt` with `pvporcupine`, `SpeechRecognition`, `PyAudio`, `openai`, `gTTS`, `pygame`, `python-dotenv`.
Create `.env.example`:
```env
# Voice Control Configuration
PORCUPINE_ACCESS_KEY=your_picovoice_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

- [ ] **Step 4: Install system and python dependencies**
Create a quick `setup_voice.sh` or run the commands:
```bash
sudo apt-get install -y portaudio19-dev flac
pip install -r requirements.txt
```

- [ ] **Step 5: Run test to verify it passes**
Run: `pytest tests/test_voice_deps.py`
Expected: PASS

- [ ] **Step 6: Commit**
```bash
git add tests/test_voice_deps.py requirements.txt .env.example
git commit -m "chore: add voice control dependencies and env template"
```

---

### Task 2: Create LLM Chat & TTS Service Module

**Files:**
- Create: `components/llm_chat.py`
- Create: `tests/test_llm_chat.py`

- [ ] **Step 1: Write the failing tests**
Create `tests/test_llm_chat.py` mocking the OpenAI and gTTS calls to ensure text is processed and audio is played via pygame.

- [ ] **Step 2: Write LLM Chat module implementation**
Create `components/llm_chat.py`. It should contain an `LLMChat` class initialized with the OpenAI key. It should have a method `generate_audio_response(prompt: str) -> str` that calls OpenAI, saves the `gTTS` output to a temp MP3, and plays it using `pygame.mixer`.

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest tests/test_llm_chat.py`
Expected: PASS

- [ ] **Step 4: Commit**
```bash
git add components/llm_chat.py tests/test_llm_chat.py
git commit -m "feat: implement LLM Chat and TTS service"
```

---

### Task 3: Create VoiceController Core Module

**Files:**
- Create: `components/voice_controller.py`
- Create: `tests/test_voice_controller.py`

- [ ] **Step 1: Write the failing initialization test**
Create `tests/test_voice_controller.py` to test that `VoiceController` loads the Porcupine engine properly (mocking PyAudio and env vars).

- [ ] **Step 2: Implement VoiceController class structure**
Create `components/voice_controller.py`. Implement the `__init__` method, loading `PORCUPINE_ACCESS_KEY`. Setup the PyAudio instance and the `SpeechRecognition` recognizer. Include a `self.robot` reference. Wrap PyAudio initialization in a `try/except` block to gracefully disable voice control and log "No microphone found" if it fails.

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest tests/test_voice_controller.py`
Expected: PASS

- [ ] **Step 4: Commit**
```bash
git add components/voice_controller.py tests/test_voice_controller.py
git commit -m "feat: create VoiceController class structure and init"
```

---

### Task 4: Implement Voice Command Parsing and Routing

**Files:**
- Modify: `components/voice_controller.py`
- Modify: `tests/test_voice_controller.py`

- [ ] **Step 1: Write parsing tests**
Add tests to `tests/test_voice_controller.py` testing the `_parse_and_execute(text)` method. Ensure "move forward" calls `self.robot.forward`, and unknown text calls the `LLMChat` module.

- [ ] **Step 2: Implement command parsing**
Add `_parse_and_execute(self, text: str)` to `VoiceController`. Use a dictionary or `if/elif` block checking for keywords (`in text.lower()`). Integrate the `LLMChat` fallback.

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest tests/test_voice_controller.py`
Expected: PASS

- [ ] **Step 4: Commit**
```bash
git add components/voice_controller.py tests/test_voice_controller.py
git commit -m "feat: implement voice command parser and LLM routing"
```

---

### Task 5: Implement the Background Listening Loop

**Files:**
- Modify: `components/voice_controller.py`
- Modify: `tests/test_voice_controller.py`

- [ ] **Step 1: Write thread lifecycle tests**
Add tests ensuring `start()` spins up a thread and `stop()` cleanly shuts down the PyAudio stream and Porcupine engine.

- [ ] **Step 2: Implement the listening state machine**
Add the `_listen_loop()` method to `VoiceController`.
1. Read PyAudio chunks and feed to `porcupine.process()`.
2. On trigger: Call `self.robot._stop_event.set()`, call `self.robot.stop()`, beep (`self.robot.buzzer.beep(0.1)`), close PyAudio stream.
3. Use `recognizer.listen()` and `recognizer.recognize_google()` inside a try/except block. On `RequestError` or `UnknownValueError`, play a timeout beep (`self.robot.buzzer.beep(0.5)`) and skip to step 5.
4. Call `_parse_and_execute()`.
5. Re-open PyAudio stream and continue.

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest tests/test_voice_controller.py`
Expected: PASS

- [ ] **Step 4: Commit**
```bash
git add components/voice_controller.py tests/test_voice_controller.py
git commit -m "feat: implement voice background listening loop"
```

---

### Task 6: Thread Safety Integration in RobotCar

**Files:**
- Modify: `robot_car_oop.py`
- Create: `tests/test_robot_car_threads.py`

- [ ] **Step 1: Write the failing thread safety tests**
Create `tests/test_robot_car_threads.py`. Test that continuous modes exit when a threading event is set, and that blocking methods run in daemon threads.

- [ ] **Step 2: Implement threading controls in RobotCar**
Modify `robot_car_oop.py`:
1. Add `self._stop_event = threading.Event()` to `__init__`.
2. Add `VoiceController` instantiation to `__init__` if `enable_voice=True`.
3. In `obstacle_avoidance` and `patrol_mode`, call `self._stop_event.clear()` at the start, and check `self._stop_event.is_set()` in the `while True` loops to `break`.
4. Update `forward()`, `backward()`, `turn_left()`, `turn_right()` to check `_stop_event.wait(duration)` instead of `time.sleep(duration)` when a duration is provided.

- [ ] **Step 3: Run test to verify it passes**
Run: `pytest tests/test_robot_car_threads.py`
Expected: PASS

- [ ] **Step 4: Commit**
```bash
git add robot_car_oop.py tests/test_robot_car_threads.py
git commit -m "feat: implement thread safety controls for voice commands"
```

---

### Task 7: Update CLI Menu and Final Testing

**Files:**
- Modify: `robot_car_oop.py`

- [ ] **Step 1: Update main menu**
Modify `main()` in `robot_car_oop.py` to ask `Enable voice control? (y/n)`. If yes, start the `VoiceController` thread. Add a cleanup step for the voice thread on exit.

- [ ] **Step 2: Manual End-to-End Test**
Run the robot car script interactively. Trigger the wake word, speak a command ("forward"), and verify movement. Trigger it again, ask a general question ("what is the capital of France?"), and verify the TTS audio plays.

- [ ] **Step 3: Commit**
```bash
git add robot_car_oop.py
git commit -m "feat: integrate voice control toggle into main menu"
```