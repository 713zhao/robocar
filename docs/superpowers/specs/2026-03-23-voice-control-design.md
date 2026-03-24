# Voice Control Integration Design Specification

## Overview
This specification details the addition of a voice control feature to the existing Raspberry Pi 4 Robot Car OOP project. The system will use a hybrid offline/online approach to allow hands-free voice commands while minimizing false positives and network usage.

## Architecture & Integration

The voice functionality will be encapsulated in a new component class, `VoiceController`, following the project's established OOP patterns.

### Component Diagram Update
```text
robot_car_oop.py (Main RobotCar class)
    ├── MotorController
    ├── UltrasonicSensor
    ├── Buzzer
    ├── ... (existing components)
    └── VoiceController (NEW - Voice recognition and command parsing)
```

### Integration Points
1.  **Component Creation:** `components/voice_controller.py` will be created.
2.  **Main Class Update:** `robot_car_oop.py` will be updated to optionally instantiate `VoiceController`.
3.  **Event Loop:** The `VoiceController` will need to run in a background thread to continuously listen for the wake word without blocking the main program's interactive menu or autonomous modes.
4.  **Callbacks/Command Routing:** The `VoiceController` will map recognized text to actions by calling methods on the parent `RobotCar` instance (e.g., `self.robot.forward()`).

## Software Stack

We will use a hybrid approach to balance reliability, latency, and ease of use:

1.  **Wake Word Engine (Offline/Local):** **Picovoice Porcupine**
    *   **Reasoning:** Highly accurate keyword spotting on Raspberry Pi with very low CPU usage. It handles the continuous listening aspect without sending audio over the network.
    *   **Keyword:** We will use one of the free built-in keywords (e.g., "porcupine", "picovoice", or "bumblebee").
    *   **API Key:** Requires a free Picovoice Access Key to initialize. This will be loaded from a `.env` file or config file to keep it secure.
2.  **Speech-to-Text Engine (Online):** **Google Speech Recognition via the `SpeechRecognition` library.**
    *   **Reasoning:** Once the wake word is triggered, capturing a few seconds of audio and sending it to Google's API provides the highest accuracy for natural language commands without requiring a heavy local language model on the Pi.
3.  **Audio Capture:** **PyAudio**
    *   **Reasoning:** Standard library for interfacing with ALSA/PortAudio on Linux to read microphone streams.
4.  **LLM Chat Engine (Online):** **OpenAI API (or compatible alternative)**
    *   **Reasoning:** To process conversational "normal chat" prompts that are not explicit robot commands.
5.  **Text-to-Speech (TTS) Engine:** **gTTS (Google Text-to-Speech) + Pygame/mpg123**
    *   **Reasoning:** Free, straightforward TTS library to generate audio responses from the LLM, which the robot can play back through its speaker.

## Hardware Requirements
*   **Microphone:** A standard USB microphone connected to the Raspberry Pi 4. (The Pi has no built-in mic).
*   **Network:** An active Wi-Fi/Ethernet connection is required for the command resolution phase (Google API).

## Workflow

The background thread inside `VoiceController` will execute the following state machine:

1.  **LISTENING (Wake Word):** Continuously read small chunks of audio from the microphone and feed them to the Porcupine engine.
2.  **TRIGGERED:** When Porcupine detects the wake word:
    *   **Safety First:** Immediately call `robot.stop()` to halt any current movement while listening.
    *   Stop the Porcupine PyAudio stream to release the ALSA microphone device.
    *   Signal the user (e.g., a short, high-pitched beep via the `Buzzer` component).
    *   Transition to RECORDING state.
3.  **RECORDING (Command):**
    *   Use the `SpeechRecognition` library's `listen()` method to capture audio until silence is detected (or a timeout occurs).
4.  **PROCESSING:**
    *   Send the captured audio to `recognize_google()`.
    *   Signal the user that processing is happening (optional, perhaps a distinct double-beep).
5.  **EXECUTION & FEEDBACK:**
    *   **Robot Command Match:** If the recognized text matches a dictionary of known commands (see below), execute the corresponding `RobotCar` method. Play a "success" beep.
    *   **LLM Chat Match (Fallback):** If the text doesn't match a robot command, treat it as a conversational prompt. 
        *   Send the text to the cloud LLM (e.g., OpenAI API).
        *   Receive the text response.
        *   Convert the response to an MP3 using `gTTS`.
        *   Play the MP3 using `pygame` or an OS-level audio player (e.g., `mpg123`). 
    *   **API Error/No Audio:** If any API fails (STT or LLM) or no speech was detected, play a "timeout" beep.
6.  **RETURN TO LISTENING:** 
    *   Re-initialize and start the Porcupine PyAudio stream.
    *   Resume listening for the wake word.

## Command Mapping & Chat Distinction

The parser will look for exact command keywords. If found, it triggers the robot action. If **no command keyword is found**, the text is sent to the LLM for chat processing.

| Recognized Keyword(s) | Action | Target `RobotCar` Method |
| :--- | :--- | :--- |
| "forward" | Move forward for a set duration | `forward(duration=2)` |
| "back", "backward" | Move backward for a set duration | `backward(duration=2)` |
| "left" | Turn left | `turn_left(duration=1)` |
| "right" | Turn right | `turn_right(duration=1)` |
| "stop", "halt" | Stop all movement | `stop()` |
| "status" | Print current status | `display_status()` |
| "distance", "how far" | Print/announce ultrasonic distance | `get_distance()` + print |
| "temperature" | Print/announce DHT11 temperature | `get_temperature_humidity()` + print |
| "patrol" | Start patrol mode | `patrol_mode(duration=30)` |
| "avoid", "obstacle" | Start obstacle avoidance | `obstacle_avoidance(duration=30)` |
| *(Any other phrase)* | Send to Cloud LLM | `handle_chat(text)` |

## Dependencies to Add (`requirements.txt`)
*   `pvporcupine`
*   `SpeechRecognition`
*   `PyAudio` (Requires system package `portaudio19-dev`)
*   `openai`
*   `gTTS`
*   `pygame` (For playing MP3 files)
*   `python-dotenv` (For API keys)

## Error Handling & Edge Cases
*   **Microphone Disconnected:** The initialization must catch PyAudio errors gracefully and log a clear message ("No microphone found") rather than crashing the main application. The voice feature will simply be disabled.
*   **Internet Disconnected:** The `recognize_google()` and LLM API calls must be wrapped in try/except blocks. If an error is caught, the system should notify the user via an offline beep/log and return to wake word listening.
*   **Audio Self-Feedback (Muting):** During LLM audio playback, the microphone must *not* be actively processed by Porcupine, otherwise the robot's own speaker output could accidentally trigger another wake word. The `RETURN TO LISTENING` step only executes *after* the TTS playback finishes.
*   **Thread Safety & Blocking:** Since the voice thread will be calling methods like `robot.forward()`, we must ensure these methods don't conflict with ongoing autonomous modes (like obstacle avoidance) and don't block the voice thread from hearing subsequent commands (like "stop"). 
    *   *Decision 1 (Stopping loops):* The `RobotCar` class will use an atomic `self._stop_event = threading.Event()` flag. When a voice command is triggered, the `VoiceController` will set this event. All continuous autonomous loops (`while True` in patrol or obstacle avoidance) must check this flag (`if self._stop_event.is_set(): break`) on every iteration to exit gracefully before the voice command executes. The `RobotCar` methods will clear (`self._stop_event.clear()`) the flag at the very start of any autonomous loop.
    *   *Decision 2 (Non-blocking):* Long-running commands like `robot.forward(duration=2)` contain `time.sleep()`. To prevent blocking the voice listener, the `VoiceController` will wrap execution of blocking `RobotCar` methods in a short-lived daemon thread (e.g., `threading.Thread(target=self.robot.forward, args=(2,), daemon=True).start()`). To prevent thread collisions (e.g., a sleeping 'forward' thread waking up and calling stop during a newly issued 'left' command), `RobotCar` methods will check the `_stop_event` flag during their sleep cycle (e.g., by replacing `time.sleep(duration)` with `if self._stop_event.wait(duration): return`), or the wake word trigger will implicitly cancel the sleep via the same event flag.
