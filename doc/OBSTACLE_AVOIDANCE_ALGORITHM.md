# Obstacle Avoidance Algorithm Documentation

## Overview

The robot implements a sophisticated multi-sensor obstacle avoidance system that combines ultrasonic distance sensing with left/right infrared obstacle sensors for intelligent autonomous navigation.

## Algorithm Architecture

### **Option 4: Combined Multi-Sensor Strategy**

The implementation uses a priority-based decision system:

```
1. Ultrasonic Distance (Primary) → Speed Control
2. Side Sensors (Secondary) → Direction & Speed Adjustment  
3. Combined Logic → Turn Direction Selection
4. Emergency Handling → Reverse if Surrounded
```

---

## Sensor Configuration

### Ultrasonic Sensor (HC-SR04)
- **GPIO Pins**: Trigger 20, Echo 21
- **Range**: 2cm - 400cm
- **Purpose**: Forward distance measurement
- **Filtering**: 5-sample moving average

### Infrared Obstacle Sensors (2x)
- **GPIO Pins**: Left 12, Right 16
- **Type**: Active LOW (0 = detected, 1 = clear)
- **Purpose**: Side clearance detection
- **Hysteresis**: 3 consecutive readings for confirmation

---

## Speed Control System

### Distance-Based Speed (Linear)

| Distance Range | Speed | Behavior |
|---------------|-------|----------|
| > 70cm | 30% | Normal forward speed |
| 50-70cm | Linear 0-30% | Gradual reduction |
| < 50cm | 0% | Complete stop |

### Speed Formula

```python
speed = ((distance - 50) / 20) * 30
speed = max(13, speed)  # Minimum 13% when moving
```

### Minimum Speed Enforcement
- **Minimum**: 13% (prevents motor stalling)
- **Exception**: 0% only when stopped (< 50cm)

---

## Hysteresis Systems

### 1. Distance Hysteresis
Prevents oscillation when distance fluctuates around threshold:

```
Stop Distance:   50cm (trigger stop)
Resume Distance: 55cm (allow resume)
```

**State Machine**:
- Stop when distance < 50cm
- Stay stopped until distance > 55cm
- Prevents rapid start/stop cycles

### 2. Obstacle Sensor Hysteresis
Debounces side sensor readings to prevent false triggers:

```
Confirm Readings: 3 consecutive
Debounce Time:    50ms between reads
```

**Logic**:
- State changes only after 3 consecutive identical readings
- Mixed readings maintain current state
- Eliminates noise and brief interruptions

---

## Distance Filtering

**Moving Average Filter**:
```python
Buffer Size: 5 samples
Update Rate: ~20 Hz (every 0.05s)
```

**Benefits**:
- Smooths jumpy ultrasonic readings
- Reduces false obstacle detections
- Provides stable speed control

**Example**:
```
Raw:      [66.2, 64.0, 63.6, 64.5, 61.6]
Filtered: 64.0cm (average)
```

---

## Turn Direction Intelligence

### Decision Matrix

| Ultrasonic | Left Sensor | Right Sensor | Action |
|-----------|-------------|--------------|--------|
| < 50cm | Clear | Clear | Turn LEFT (default) |
| < 50cm | Clear | Blocked | Turn LEFT |
| < 50cm | Blocked | Clear | Turn RIGHT |
| < 50cm | Blocked | Blocked | REVERSE 0.5s → Turn LEFT |

### Turn Parameters
- **Speed**: 20% during turns
- **Increment**: ~10 degrees per iteration
- **Duration**: 0.15s turn + 0.2s check
- **Target**: Progressive threshold (70cm → 60cm → 55cm)
- **Max Turns**: 36 iterations (full rotation)

### Progressive Threshold System

To prevent getting stuck in tight spaces, the clear path threshold lowers progressively:

| Turn Count | Clear Threshold | Reason |
|-----------|----------------|--------|
| 1-10 | 70cm | Normal clearance |
| 11-20 | 60cm | Reduce requirement |
| 21-30 | 55cm | Tight space mode |
| 31-36 | 55cm | Minimum clearance |

### Escape Strategy (Turn 15)

If stuck after 15 turns without finding clearance:
1. Back up for 1.0 second at 25% speed
2. Switch turn direction (left → right or right → left)
3. Continue turning with new direction

---

## Side Sensor Integration

### During Forward Motion

#### High Speed (>70cm clear ahead)
```python
if side_blocked:
    speed = 30% * 0.8 = 24%  # 80% of normal
    print("Tight space - cautious speed")
```

#### Slow Down Zone (50-70cm)
```python
if side_blocked:
    speed = calculated_speed * 0.7  # 70% reduction
    speed = max(13, speed)
    print("Side obstacle - reducing speed")
```

### Benefits
- Prevents scraping walls
- Smoother navigation in corridors
- Early warning of tight spaces

---

## State Management

### Primary States

```python
is_stopped: bool
    - True: Robot stopped, distance < 50cm
    - False: Robot moving
    - Hysteresis: Requires 55cm to clear

stuck_counter: int
    - Counts iterations stuck in hysteresis zone
    - Forces turn after 10 cycles (~5 seconds)
    - Prevents infinite waiting

last_left_blocked: bool
last_right_blocked: bool
    - Track previous side sensor states
    - Reduce console spam
    - Only print on state change
```

---

## Sensor Failure Handling

### Ultrasonic Failure Detection

```python
max_failed_readings = 10
failed_readings = 0

if distance is None:
    failed_readings += 1
    if failed_readings >= max_failed_readings:
        # DISABLE AUTONOMOUS MODE
        autonomous_mode = False
        buzzer.beep(0.2) × 3  # Alert user
```

### Safety Features
- Stops immediately on sensor failure
- Requires manual re-enable
- Prevents dangerous blind navigation
- Audio alert for user attention

---

## Debug Information

### Console Output Format

```
Distance: 56.4cm (raw: 55.9cm) | Speed: 13% | Buffer: 5 | Stopped: False
   DEBUG: Side sensors - Left: CLEAR, Right: BLOCKED
   DEBUG: Setting motor speed to 13%
   DEBUG: Moving forward at 13%
```

### Key Metrics Displayed
1. **Filtered Distance**: Moving average result
2. **Raw Distance**: Direct sensor reading
3. **Current Speed**: Motor PWM percentage
4. **Buffer Size**: Filter sample count
5. **Stopped State**: Hysteresis status
6. **Side Status**: Obstacle sensor states

---

## Operational Flow

### Main Loop (20 Hz)

```
┌─────────────────────────────┐
│  Read Ultrasonic Distance   │
│  Apply Moving Average       │
└──────────┬──────────────────┘
           │
           ├─── < 50cm ──────────┐
           │                     │
           │  ┌──────────────────▼────────┐
           │  │ Check Side Sensors        │
           │  │ Choose Turn Direction     │
           │  │ Execute Turn (20% speed)  │
           │  │ Loop until > 70cm clear   │
           │  └───────────────────────────┘
           │
           ├─── 50-70cm ─────────┐
           │                     │
           │  ┌──────────────────▼────────┐
           │  │ Calculate Linear Speed    │
           │  │ Check Side Sensors        │
           │  │ Reduce if tight space     │
           │  │ Apply minimum 13%         │
           │  │ Move forward              │
           │  └───────────────────────────┘
           │
           └─── > 70cm ──────────┐
                                 │
              ┌──────────────────▼────────┐
              │ Set speed to 30%          │
              │ Check Side Sensors        │
              │ Reduce to 24% if tight    │
              │ Move forward              │
              └───────────────────────────┘
```

---

## Web Interface Control

### Autonomous Mode Routes

```
GET /autonomous?action=start   → Enable autonomous mode
GET /autonomous?action=stop    → Disable autonomous mode  
GET /autonomous?action=status  → Get current status
```

### Real-time Monitoring
- Auto-refresh status every 2 seconds
- Visual status indicator (ACTIVE/STOPPED)
- Live video feed with overlay
- Distance/speed/sensor display on video

---

## Performance Characteristics

### Response Times
- **Loop Rate**: 20 Hz (50ms cycle)
- **Turn Check**: 350ms per iteration (150ms turn + 200ms check)
- **Sensor Read**: <5ms per sensor
- **Filter Lag**: ~250ms (5 samples @ 50ms)

### Accuracy
- **Distance**: ±2cm (filtered)
- **Speed Control**: ±1% PWM
- **Turn Angle**: ±3 degrees per iteration

---

## Best Practices

### Starting Autonomous Mode
1. Ensure sensors are working (run self-test)
2. Start in open area (>100cm clearance)
3. Monitor video feed initially
4. Keep stop button accessible

### Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Stops immediately | Object at 50cm | Move obstacle or robot |
| Won't turn | Stuck in hysteresis | Waits 10 cycles then auto-turns |
| Keeps turning | Tight corner/space | Uses progressive threshold (70→55cm) |
| Sensor disabled | 10+ failed readings | Restart robot, check wiring |
| Oscillating | Speed too high | Already limited to 13% min |
| Scraping walls | Side sensors off | Check sensor connections |
| Stuck in corner | No escape path | Backs up at turn 15, reverses direction |

---

## Future Enhancements

### Potential Improvements
1. **Adaptive Speed**: Learn optimal speeds for different environments
2. **Path Memory**: Remember successful routes
3. **Priority Zones**: Favor certain directions (e.g., prefer right)
4. **Obstacle Mapping**: Build 2D map of environment
5. **Speed Profiles**: Different profiles for indoor/outdoor
6. **AI Integration**: Machine learning for better decision making

---

## Code Location

- **Main Algorithm**: `robot_main.py` → `Robot.obstacle_avoidance_loop()`
- **Ultrasonic Sensor**: `components/ultrasonic_sensor.py`
- **Obstacle Sensors**: `components/obstacle_sensor.py`
- **Motor Control**: `components/motor_controller.py`
- **Web Interface**: `templates/index.html`

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | Jan 12, 2026 | Initial linear speed control |
| 2.0 | Jan 12, 2026 | Added distance filtering & hysteresis |
| 3.0 | Jan 12, 2026 | Multi-sensor integration (Option 4) |
| 3.1 | Jan 12, 2026 | Obstacle sensor hysteresis/debouncing |
| 3.2 | Jan 13, 2026 | Progressive threshold & escape strategy |

---

## Author

Eric (713zhao)

## License

Part of the makerobo_code project
