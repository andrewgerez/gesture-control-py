# 🎮 Gesture Control - Hand Gesture Recognition & Keyboard Control

A Python desktop software that uses the webcam to detect and track hands in real-time, identifying specific gestures and emitting keyboard events to control the browser.

## 🎯 Features

- **Real-time hand detection** using MediaPipe
- **Smooth tracking** with exponential smoothing of landmarks
- **Detection of 5 gestures**:
  - 🔺 Swipe up → `ArrowUp`
  - 🔻 Swipe down → `ArrowDown`
  - ◀️ Swipe left → `ArrowLeft`
  - ▶️ Swipe right → `ArrowRight`
  - ✋ Pinch (thumb + index) → `Enter`
- **Futuristic visual interface** with color-coded finger landmarks
- **Configurable debounce** to prevent multiple triggers
- **Real-time FPS** and visual indicators

## 📋 System Requirements

- Python 3.11+
- Connected webcam
- Linux, macOS, or Windows

## 🚀 Installation

### 1. Navigate to directory
```bash
cd gesture-controll-py
```

### 2. Create a virtual environment (optional but recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python main.py
```

## 🎮 Controls

| Key | Action |
|-----|--------|
| **SPACE** | Pause/Resume detection |
| **C** | Reset detector |
| **ESC** | Exit application |

## 📊 Visual Interface

The application displays:

- **Color-coded landmarks**: Each finger has a different color
  - 🟥 Thumb: Pink
  - 🟨 Index: Yellow
  - 🟧 Middle: Orange
  - 🟦 Ring: Blue
  - 🟦 Pinky: Cyan

- **Hand skeleton**: Lines connecting the joints
- **Glow effect**: Joints with glowing appearance
- **HUD**: Shows FPS, status, and last detected gesture

## 🛠️ Modular Architecture

```
gesture-controll-py/
├── main.py                  # Main application
├── camera.py                # Webcam management
├── hand_tracking.py         # Hand detection with MediaPipe
├── gesture_detection.py     # Gesture recognition
├── keyboard_controller.py   # Keyboard event emission
├── requirements.txt         # Dependencies
└── README.md               # This file
```

### Modules

#### `camera.py`
Manages webcam video capture with:
- Resolution configuration (1280x720 default)
- Latency optimization
- Horizontal mirroring for natural experience

#### `hand_tracking.py`
Hand detection and tracking with:
- MediaPipe Hands for reliable detection
- Exponential smoothing of landmarks (reduces jitter)
- Landmark drawing with glow effect
- Hand position and velocity calculation

#### `gesture_detection.py`
Gesture recognition with:
- Pinch detection based on finger distance
- Swipe detection based on hand velocity
- Per-gesture debouncing
- Gesture history tracking

#### `keyboard_controller.py`
Keyboard event emission with:
- Support for arrow keys and Enter
- Debounce to prevent multiple triggers
- Press duration control

#### `main.py`
Main application with:
- Processing loop
- UI rendering
- State management (pause/resume)

## ⚙️ Advanced Configuration

### Adjust Swipe Sensitivity

Edit `main.py` in the `__init__` function:

```python
self.gesture_detector = GestureDetector(
    swipe_threshold=0.1,        # 0-1: higher = more sensitive
    swipe_min_distance=50,      # pixels: minimum distance to register
    pinch_threshold=0.05,       # 0-1: higher = easier to detect
    debounce_ms=300             # ms: minimum time between gestures
)
```

### Adjust Landmark Smoothing

Edit `main.py` in the `__init__` function:

```python
self.hand_tracker = HandTracker(
    smoothing_factor=0.5,  # 0-1: higher = smoother (adds lag)
    min_detection_confidence=0.7
)
```

## 🔧 Troubleshooting

### Camera not detected
```bash
# Linux: check device
ls /dev/video*

# Test with OpenCV
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Error')"
```

### Poor/jittery detection
- Increase `smoothing_factor` in `hand_tracking.py`
- Decrease `swipe_min_distance` for higher sensitivity
- Improve environment lighting

### Gestures not working in specific applications
- Some browsers may block keyboard event emission
- Configure system permissions to allow keyboard control
- Test with a text editor first

## 📈 Performance Metrics

The application is optimized for:
- **Low latency**: ~30-50ms between gesture and action
- **Smoothness**: 30+ FPS on modest hardware
- **Reliability**: Debounce and gesture validation

## 🎨 Visual Customization

### Change finger colors

Edit `hand_tracking.py`:

```python
FINGER_COLORS = {
    "thumb": (255, 0, 127),    # BGR format
    "index": (0, 255, 255),
    "middle": (0, 165, 255),
    "ring": (255, 0, 0),
    "pinky": (255, 127, 0),
}
```

### Adjust transparency

Edit `hand_tracking.py` and `main.py`:

```python
alpha = 0.3  # 0-1: higher = more opaque
cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
```

## 🚀 Future Ideas

- [ ] Support for both hands (two-hand gestures)
- [ ] More gestures: V-sign, thumbs up, peace sign, etc.
- [ ] Integrated eye tracking
- [ ] Browser extension integration via WebSocket
- [ ] Electron integration for desktop applications
- [ ] Per-user calibration system
- [ ] Video recording for analysis
- [ ] Web dashboard for remote configuration
- [ ] Mouse movement gesture support
- [ ] Custom ML training for new gestures

## 📝 License

MIT License - Free to use and modify

## 👥 Contributions

Contributions welcome! Feel free to:
- Report bugs
- Suggest new features
- Improve documentation
- Optimize performance

## 🤝 Author

Developed as part of the Innovation project - AGSoftware Engineering

---

**Note**: For maximum compatibility, run on a Linux environment. macOS and Windows work but may have more restrictive keyboard permissions.
