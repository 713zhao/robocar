# Robot Sound Files

This directory contains audio files for robot sound effects.

## Audio File Format
- **Format**: WAV (recommended) or MP3
- **Naming**: Must match sound event names
- **Sample Rate**: 16000 Hz or 22050 Hz recommended
- **Channels**: Mono preferred for smaller file size

## Required Sound Files

Place audio files with these exact names in this directory:

1. **startup.wav** - Robot initialization complete
2. **auto_start.wav** - Autonomous mode activated
3. **auto_stop.wav** - Autonomous mode stopped
4. **obstacle.wav** - Obstacle detected/stopping
5. **turn_start.wav** - Starting turn maneuver
6. **path_clear.wav** - Clear path found after turn
7. **escape.wav** - Escape maneuver triggered
8. **stuck.wav** - Max turn duration reached

## Creating Sound Files

### Using Text-to-Speech (espeak)
```bash
# Install espeak if not already installed
sudo apt-get install espeak

# Generate sound files
espeak "Startup complete" -w startup.wav
espeak "Autonomous mode activated" -w auto_start.wav
espeak "Autonomous mode stopped" -w auto_stop.wav
espeak "Obstacle detected" -w obstacle.wav
espeak "Turning" -w turn_start.wav
espeak "Path clear" -w path_clear.wav
espeak "Escape maneuver" -w escape.wav
espeak "Stuck" -w stuck.wav
```

### Using Online Tools
- **Text-to-Speech**: https://ttsmp3.com/
- **Sound Effects**: https://freesound.org/

### Recording Custom Audio
Use any audio recording tool and save as WAV format:
```bash
arecord -f cd -d 2 startup.wav
```

## Testing Audio Playback
```bash
# Test a sound file
aplay startup.wav

# Adjust volume
alsamixer
```

## Configuration

Enable/disable audio playback in the web interface:
- **Master Sound Enable**: Turn all sounds on/off
- **Use Buzzer**: Use built-in buzzer for beeps
- **Use Audio Files**: Play WAV files through speaker
- Individual sound toggles for each event

## Notes

- Audio files are optional - robot will use buzzer patterns by default
- Both buzzer and audio can be enabled simultaneously
- If a WAV file is missing, the sound will be skipped silently
- Playback is non-blocking to avoid interrupting robot operation
