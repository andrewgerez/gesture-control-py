# 🏗️ Architecture - Gesture Control

Overview of the project architecture.

## 📊 Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      GESTURE CONTROL                         │
│                        (main.py)                             │
└────────┬─────────────────────────┬─────────────────────┘
         │                             │
    ┌────▼──────┐          ┌──────────▼────┐
    │  CAMERA   │          │ GESTURE LOGIC  │
    │  (camera. │          │                │
    │    py)    │          ├────────────────┤
    │           │          │ Hand Tracking  │
    │ - Init    │          │ (hand_track    │
    │ - Capture │          │   ing.py)      │
    │ - Release │          │                │
    └────┬──────┘          │ Gesture Detect │
         │                 │ (gesture_      │
    ┌────▼────────┐        │  detection.py) │
    │   WEBCAM    │        └────────┬───────┘
    │             │                 │
    │ 1280x720    │        ┌────────▼──────────┐
    │ 30 FPS      │        │ KEYBOARD OUTPUT   │
    │ Mirrored    │        │(keyboard_        │
    └─────────────┘        │ controller.py)   │
                           │                  │
                           │ - ArrowUp        │
                           │ - ArrowDown      │
                           │ - ArrowLeft      │
                           │ - ArrowRight     │
                           │ - Enter          │
                           └──────────────────┘
```

## 🔄 Data Flow

```
Webcam Frame
    ▼
┌──────────────────────┐
│ CameraManager        │ camera.py
│ - get_frame()        │
└──────────┬───────────┘
           ▼
      ┌─────────────────────┐
      │ OpenCV BGR Image    │
      │ (1280x720)          │
      └─────────┬───────────┘
                ▼
      ┌──────────────────────────┐
      │ HandTracker.detect()     │ hand_tracking.py
      │ - RGB conversion         │
      │ - MediaPipe inference    │
      │ - Smoothing (EMA)        │
      └──────────┬───────────────┘
                 ▼
      ┌──────────────────────┐
      │ HandLandmarks        │
      │ - 21 3D points       │
      │ - Handedness         │
      │ - Confidence         │
      └──────────┬───────────┘
                 ▼
      ┌────────────────────────────────┐
      │ GestureDetector.detect()       │ gesture_detection.py
      │ - Position history             │
      │ - Velocity calculation         │
      │ - Pinch detection              │
      │ - Swipe detection              │
      │ - Debounce                     │
      └──────────┬─────────────────────┘
                 ▼
      ┌──────────────────────┐
      │ Gesture              │
      │ SWIPE_UP / DOWN /    │
      │ LEFT / RIGHT / PINCH │
      └──────────┬───────────┘
                 ▼
      ┌────────────────────────────────┐
      │ KeyboardController.press_key() │ keyboard_controller.py
      │ - Map gesture → key            │
      │ - Emit event via pynput        │
      │ - Debounce per key             │
      └────────────────────────────────┘
                 ▼
            System
         (Browser, App)
```

## 📁 File Structure

```
gesture-controll-py/
│
├── 🎯 ENTRY POINT
│   └── main.py              Main application loop
│       └── demo_advanced.py Version with debug and statistics
│
├── 📦 CORE MODULES
│   ├── camera.py            Video capture
│   ├── hand_tracking.py     Hand detection with MediaPipe
│   ├── gesture_detection.py Gesture recognition
│   └── keyboard_controller.py Keyboard event emission
│
├── ⚙️ CONFIGURATION
│   └── config.py            Centralized parameters
│
├── 🧪 TESTS & DEBUG
│   └── test_camera.py       Camera and dependencies test
│
├── 📚 DOCUMENTATION
│   ├── README.md            Main documentation
│   ├── QUICKSTART.md        Quick guide (5 min)
│   ├── GESTURES.md          Details of each gesture
│   ├── INTEGRATION.md       Integration guide
│   └── ARCHITECTURE.md      This file
│
├── 🔧 SETUP
│   ├── requirements.txt     Python dependencies
│   ├── install.sh           Installation script
│   └── .gitignore           Files ignored in git
```

## 🧩 Detailed Modules

### camera.py - Camera Management

```python
CameraManager
├── __init__(camera_index, width, height)
├── get_frame() → (bool, np.ndarray)
├── get_frame_shape() → (height, width)
├── release()
└── [Uses OpenCV VideoCapture]
```

**Responsibilities:**
- Initialize and configure camera
- Capture frames in real-time
- Horizontally mirror (UX)
- Optimize latency (buffer size = 1)

**Configuration:**
```python
CAMERA_INDEX = 0      # Which camera
CAMERA_WIDTH = 1280   # Resolution
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
```

### hand_tracking.py - Hand Detection

```python
HandTracker
├── __init__(smoothing_factor, min_detection_confidence)
├── detect(frame) → HandLandmarks | None
│   ├── Convert BGR → RGB
│   ├── MediaPipe.Hands inference
│   ├── Apply smoothing (EMA)
│   └── Return HandLandmarks
├── draw_landmarks(frame, landmarks, ...) → frame
│   ├── Draw connections (skeleton)
│   ├── Draw joints with glow
│   └── Apply transparency
├── get_finger_positions(landmarks) → dict
├── get_hand_center(landmarks) → (x, y)
├── get_hand_velocity(landmarks, prev) → (vx, vy)
└── release()

HandLandmarks (dataclass)
├── landmarks: List[(x, y, z)]  # 21 points
├── handedness: str             # "Right" | "Left"
└── confidence: float           # 0-1
```

**Smoothing (EMA):**
```
new_pos = α * prev_pos + (1 - α) * curr_pos
α = SMOOTHING_FACTOR (0.5 default)
```

**Finger Colors:**
- 🟥 Thumb: (255, 0, 127) Pink
- 🟨 Index: (0, 255, 255) Yellow
- 🟧 Middle: (0, 165, 255) Orange
- 🟦 Ring: (255, 0, 0) Blue
- 🟦 Pinky: (255, 127, 0) Cyan

### gesture_detection.py - Gesture Recognition

```python
Gesture (Enum)
├── SWIPE_UP → "arrow_up"
├── SWIPE_DOWN → "arrow_down"
├── SWIPE_LEFT → "arrow_left"
├── SWIPE_RIGHT → "arrow_right"
├── PINCH → "enter"
└── NONE → "none"

GestureDetector
├── __init__(swipe_threshold, swipe_min_distance, ...)
├── detect(landmarks, frame_width, frame_height, velocity) → Gesture
│   ├── Add position to history
│   ├── Check debounce
│   ├── Detect pinch
│   └── Detect swipe
├── _detect_pinch(landmarks) → bool
│   └── If distance(thumb, index) < threshold
├── _detect_swipe(velocity) → Gesture
│   ├── Calculate magnitude and direction
│   └── Return gesture based on dominant axis
└── get_gesture_key(gesture) → str
```

**Pinch Detection:**
```
distance = sqrt((thumb_x - index_x)² + (thumb_y - index_y)²)
If distance < PINCH_THRESHOLD (0.05) → Pinch
```

**Swipe Detection:**
```
magnitude = sqrt(vx² + vy²)
If magnitude < SWIPE_MIN_DISTANCE → ignore

norm_vx = vx / magnitude
norm_vy = vy / magnitude

If norm_vy < -0.5 → Swipe Up
If norm_vy > 0.5 → Swipe Down
If norm_vx < -0.5 → Swipe Left
If norm_vx > 0.5 → Swipe Right
```

### keyboard_controller.py - Event Emission

```python
KeyboardController
├── __init__(press_duration_ms)
├── press_key(key_name, force) → bool
│   ├── Validate key in KEY_MAP
│   ├── Check debounce
│   ├── Press and release
│   └── Update last_key_press_time
├── type_text(text) → bool
├── release_all()
└── KEY_MAP: Dict[str, Key]
    ├── "up" → Key.up
    ├── "down" → Key.down
    ├── "left" → Key.left
    ├── "right" → Key.right
    └── "return" → Key.enter
```

**Uses pynput for global event emission.**

## 🔄 Processing Cycle

### Per Frame

1. **Capture** (2ms)
   ```
   camera.get_frame() → BGR image
   ```

2. **Hand Detection** (15ms)
   ```
   hand_tracker.detect(frame)
   → HandLandmarks with smoothing applied
   ```

3. **Velocity Calculation** (1ms)
   ```
   hand_tracker.get_hand_velocity(curr, prev)
   → (vx, vy)
   ```

4. **Gesture Recognition** (3ms)
   ```
   gesture_detector.detect(landmarks, vx, vy)
   → Gesture enum
   ```

5. **Event Emission** (5ms)
   ```
   keyboard.press_key(gesture_key)
   → System receives key
   ```

6. **Rendering** (4ms)
   ```
   hand_tracker.draw_landmarks()
   - Draw skeleton
   - Draw joints
   - Apply transparency
   ```

7. **Display** (2ms)
   ```
   cv2.imshow() → window on screen
   ```

**Total: ~30ms per frame (33 FPS)**

## 💾 Configuration & Profiles

```
config.py
├── CAMERA_* (resolution, FPS)
├── SMOOTHING_FACTOR (0-1)
├── SWIPE_THRESHOLD (sensitivity)
├── SWIPE_MIN_DISTANCE (pixels)
├── PINCH_THRESHOLD (0-1)
├── GESTURE_DEBOUNCE_MS (ms)
├── KEY_PRESS_DURATION_MS (ms)
├── FINGER_COLORS (BGR)
└── PROFILES
    ├── sensitive
    ├── normal
    └── conservative
```

## 🎨 Rendering

### Layers

```
Original Frame
    ↓
+ Skeleton (colored lines)
    ↓
+ Joints (circles + glow)
    ↓
+ Overlay (transparency 0.3)
    ↓
+ Text (FPS, gestures)
    ↓
Final Result
```

### Performance

| Operation | Time |
|----------|-------|
| Capture | 2ms |
| Detection (MediaPipe) | 15ms |
| Processing | 10ms |
| Rendering | 6ms |
| **Total** | **~33ms** |
| **FPS** | **30** |

## 🔗 Dependencies

```
camera.py
  └─ OpenCV (cv2)
       └─ NumPy

hand_tracking.py
  ├─ MediaPipe
  ├─ OpenCV (cv2)
  └─ NumPy

gesture_detection.py
  ├─ hand_tracking.py (HandLandmarks)
  └─ math

keyboard_controller.py
  └─ pynput

main.py / demo_advanced.py
  ├─ camera.py
  ├─ hand_tracking.py
  ├─ gesture_detection.py
  ├─ keyboard_controller.py
  └─ OpenCV (cv2)
```

## 🚀 Extensibility

### Add New Gesture

1. In `gesture_detection.py`:
   ```python
   class Gesture(Enum):
       NEW_GESTURE = "new_key"
   ```

2. In `GestureDetector.detect()`:
   ```python
   if self._detect_new_gesture(landmarks):
       return Gesture.NEW_GESTURE
   ```

3. In `keyboard_controller.py`:
   ```python
   KEY_MAP = {
       "new_key": Key.space,
   }
   ```

### Integration with Other Systems

- **WebSocket Server**: For browser extension
- **REST API**: For remote control
- **HTTP Events**: For web integration
- **Network Socket**: For custom applications

## 📈 Optimizations Implemented

1. **Landmark Smoothing**: Reduces jitter
2. **Minimized Buffer**: Reduces latency (buffer=1)
3. **Exponential EMA**: Efficient smoothing
4. **Debounce**: Prevents multiple triggers
5. **Mirrored Frame**: Better UX
6. **Implicit Threading**: OpenCV uses threads

## 🔐 Security

- No internet connection (100% local)
- No biometric data storage
- No sensitive permissions requested
- Keyboard event emission only

---

**Next Reading:**
- [GESTURES.md](GESTURES.md) - Details of each gesture
- [config.py](config.py) - Tuning parameters
- [INTEGRATION.md](INTEGRATION.md) - Integration with other apps
