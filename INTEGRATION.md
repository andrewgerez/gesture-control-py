# 🔌 Integration Guide - Gesture Control

This document describes how to integrate Gesture Control with other applications and systems.

## 🌐 Browser Extension (Future)

Planned for version 2.0: Extension for Chrome/Firefox that receives events via WebSocket.

### Planned Architecture

```
┌─────────────────────┐
│  Gesture Control    │
│  (Desktop App)      │
└──────────┬──────────┘
           │
           │ WebSocket
           │
┌──────────▼──────────┐
│ Browser Extension   │
│ (Content Script)    │
└──────────┬──────────┘
           │
           │ DOM Events
           │
┌──────────▼──────────┐
│   Web Application   │
│    (JavaScript)     │
└─────────────────────┘
```

### Code Example (when implemented)

```python
# websocket_server.py (future)
import asyncio
import websockets

async def handle_gesture(websocket, path):
    async for message in websocket:
        # Receive gestures from Gesture Control
        gesture = json.loads(message)
        await broadcast(gesture)

# In the browser's JavaScript application
const socket = new WebSocket('ws://localhost:8765');
socket.onmessage = (event) => {
    const gesture = JSON.parse(event.data);
    if (gesture.type === 'swipe_up') {
        window.scrollUp();
    }
};
```

---

## 💻 Electron Integration

For Electron applications (desktop).

### Structure

```
electron-app/
├── main.js                 # Main process
├── preload.js             # Preload script
├── renderer/
│   └── index.js          # Renderer process
└── gesture-control/
    ├── main.py           # Gesture Control
    └── requirements.txt
```

### Implementation

**preload.js:**
```javascript
const { contextBridge, ipcMain } = require('electron');
const { spawn } = require('child_process');

// Start Gesture Control in background
const gestureProcess = spawn('python', ['gesture-control/main.py']);

contextBridge.exposeInMainWorld('gesture', {
  onSwipeUp: (callback) => ipcMain.handle('gesture:swipe-up', callback),
  onSwipeDown: (callback) => ipcMain.handle('gesture:swipe-down', callback),
  // ... other gestures
});
```

**renderer/index.js:**
```javascript
window.gesture.onSwipeUp(() => {
    console.log('Swipe detected!');
    scrollUp();
});
```

---

## 🎮 Game Integration

To use Gesture Control in simple games (Pygame, Godot, etc).

### Pygame Example

```python
import pygame
from gesture_control.main import GestureControlApp
from gesture_control.gesture_detection import Gesture

class GameWithGestures:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 600))
        self.gesture_app = GestureControlApp()
        
    def handle_gesture(self, gesture):
        if gesture == Gesture.SWIPE_UP:
            self.player.move_up()
        elif gesture == Gesture.SWIPE_DOWN:
            self.player.move_down()
        # ... etc
        
    def run(self):
        while True:
            gesture = self.gesture_app.get_latest_gesture()
            if gesture:
                self.handle_gesture(gesture)
            
            pygame.display.flip()
```

---

## 🔧 Modify Behavior

### Add New Event Type

**In gesture_detection.py:**
```python
class Gesture(Enum):
    # ... existing gestures
    TWO_FINGER_TAP = "two_finger_tap"  # New
```

**In gesture_detection.py (GestureDetector):**
```python
def detect(self, landmarks, ...):
    # ... existing detection
    
    # New gesture
    if self._detect_two_finger_tap(landmarks):
        return Gesture.TWO_FINGER_TAP
```

**In keyboard_controller.py:**
```python
KEY_MAP = {
    # ... existing
    "two_finger_tap": Key.space,  # New
}
```

### Customize Output

Instead of keyboard, emit custom events:

```python
# custom_output.py
import json
import socket

class CustomOutput:
    def __init__(self, host='localhost', port=9999):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((host, port))
    
    def send_gesture(self, gesture_name):
        message = {
            'type': 'gesture',
            'name': gesture_name,
            'timestamp': time.time()
        }
        self.socket.send(json.dumps(message).encode())
```

**In main.py:**
```python
def _execute_gesture(self, gesture: Gesture):
    custom_output.send_gesture(gesture.value)
```

---

## 📡 Network Control

To control remote applications via gestures.

### REST API Example

```python
# api_server.py
from flask import Flask
import threading
from main import GestureControlApp

app = Flask(__name__)
gesture_app = GestureControlApp()

@app.route('/gesture/latest')
def get_latest_gesture():
    return {
        'gesture': gesture_app.gesture_detector.last_gesture.value,
        'timestamp': gesture_app.gesture_detector.last_gesture_time
    }

if __name__ == '__main__':
    # Run Gesture Control in thread
    control_thread = threading.Thread(target=gesture_app.run, daemon=True)
    control_thread.start()
    
    # Start server
    app.run(host='0.0.0.0', port=5000)
```

**Client (JavaScript):**
```javascript
setInterval(async () => {
    const response = await fetch('http://localhost:5000/gesture/latest');
    const data = await response.json();
    console.log('Gesture:', data.gesture);
}, 100);
```

---

## 🎯 OpenCV Pipeline Integration

For applications that use OpenCV.

```python
# opencv_pipeline.py
import cv2
from hand_tracking import HandTracker
from gesture_detection import GestureDetector

class OpenCVGesturePipeline:
    def __init__(self, pipeline_function):
        self.tracker = HandTracker()
        self.detector = GestureDetector()
        self.pipeline_fn = pipeline_function
    
    def process(self, frame):
        # Your custom pipeline
        processed = self.pipeline_fn(frame)
        
        # Add gesture detection
        landmarks = self.tracker.detect(processed)
        if landmarks:
            gesture = self.detector.detect(landmarks, ...)
            self.tracker.draw_landmarks(processed, landmarks)
        
        return processed, gesture

# Usage
def my_pipeline(frame):
    # Your transformations
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return gray

pipeline = OpenCVGesturePipeline(my_pipeline)
```

---

## 📊 Data Export & Analytics

For gesture usage analysis.

```python
# analytics.py
import csv
from datetime import datetime

class GestureAnalytics:
    def __init__(self, log_file='gestures.csv'):
        self.log_file = log_file
        self.gestures_detected = []
    
    def log_gesture(self, gesture, confidence):
        entry = {
            'timestamp': datetime.now().isoformat(),
            'gesture': gesture.value,
            'confidence': confidence,
        }
        self.gestures_detected.append(entry)
    
    def export(self):
        with open(self.log_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['timestamp', 'gesture', 'confidence'])
            writer.writeheader()
            writer.writerows(self.gestures_detected)
    
    def get_statistics(self):
        return {
            'total_gestures': len(self.gestures_detected),
            'gestures_per_type': self._count_by_type(),
            'average_confidence': self._avg_confidence()
        }
```

---

## 🔐 Security Considerations

### Permission Restrictions

**Linux:** Gesture Control needs permissions for:
- Access to `/dev/video*` (webcam)
- Emit keyboard events via `/dev/input`

**Solution:**
```bash
# Add user to video group
sudo usermod -aG video $USER

# For keyboard permissions (optional)
sudo usermod -aG input $USER
```

### Safe Event Emission

```python
# keyboard_controller.py - improved
class SafeKeyboardController:
    SAFE_KEYS = {'up', 'down', 'left', 'right', 'return'}
    
    def press_key(self, key_name):
        if key_name not in self.SAFE_KEYS:
            raise ValueError(f'Key not allowed: {key_name}')
        # ... rest of implementation
```

---

## 🧪 Testing Integration

```python
# test_integration.py
import unittest
from unittest.mock import Mock, patch
from gesture_detection import GestureDetector, Gesture
from keyboard_controller import KeyboardController

class TestGestureKeyboardIntegration(unittest.TestCase):
    def setUp(self):
        self.detector = GestureDetector()
        self.keyboard = KeyboardController()
    
    def test_gesture_to_key_mapping(self):
        self.assertEqual(
            self.detector.get_gesture_key(Gesture.SWIPE_UP),
            'up'
        )
    
    def test_keyboard_press(self):
        with patch('pynput.keyboard.Controller.press') as mock_press:
            self.keyboard.press_key('up')
            mock_press.assert_called()
```

---

## 📚 Useful Resources

- MediaPipe Hands: https://google.github.io/mediapipe/
- OpenCV: https://opencv.org/
- pynput: https://pypi.org/project/pynput/
- WebSocket: https://websockets.readthedocs.io/
