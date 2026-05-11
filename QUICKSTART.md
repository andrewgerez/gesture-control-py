# ⚡ Quick Start - Gesture Control

Get started in **5 minutes**.

## 1. Check Requirements

```bash
# Python 3.11+
python3 --version

# Connected webcam
ls /dev/video0  # Linux
# or open camera app to test
```

## 2. Install Dependencies

```bash
# Option A: Automatic script (recommended)
chmod +x install.sh
./install.sh

# Option B: Manual
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 3. Test Camera

```bash
python3 test_camera.py
```

You should see the camera working. If not, see [Troubleshooting](#troubleshooting).

## 4. Run Application

```bash
python3 main.py
```

A window with webcam video will open. You will see:
- 📹 Webcam video stream
- 🎨 Color-coded hand landmarks
- 📊 FPS and status

## 5. Try Some Gestures

Raise your hand and:

| Gesture | What to do |
|---------|-----------|
| **Swipe Up** | Move hand up quickly |
| **Swipe Down** | Move hand down quickly |
| **Swipe Left** | Move hand to the left |
| **Swipe Right** | Move hand to the right |
| **Pinch** | Bring thumb and index together |

You will see the key being pressed:
- ↑ ArrowUp
- ↓ ArrowDown
- ← ArrowLeft
- → ArrowRight
- ✓ Enter

## 🎮 Additional Controls

| Key | Action |
|-----|--------|
| **SPACE** | Pause/Resume |
| **C** | Reset detector |
| **ESC** | Exit |

## 🔧 Adjust Sensitivity

1. Open `config.py`
2. Look for `ACTIVE_PROFILE`
3. Change to `"sensitive"` or `"conservative"`

```python
# In config.py
ACTIVE_PROFILE = "sensitive"   # Easier to detect
ACTIVE_PROFILE = "normal"      # Recommended default
ACTIVE_PROFILE = "conservative" # Fewer false positives
```

## 🐛 Troubleshooting

### Camera not working
```bash
# Check if it exists
ls /dev/video*

# Test with Python
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'ERROR')"

# Linux: permissions
sudo usermod -aG video $USER
```

### Gestures not detected
1. Check lighting (important!)
2. Increase `SWIPE_MIN_DISTANCE` in `config.py` to 30
3. Increase `PINCH_THRESHOLD` to 0.07
4. Make larger, slower gestures

### Too many false positives
1. Increase `GESTURE_DEBOUNCE_MS` to 500
2. Decrease `SMOOTHING_FACTOR` to 0.3
3. Make cleaner gestures

## 📚 Next Steps

- [ ] Read [GESTURES.md](GESTURES.md) to understand each gesture better
- [ ] Explore [config.py](config.py) for advanced tweaks
- [ ] Test [demo_advanced.py](demo_advanced.py) for extra features
- [ ] Read [INTEGRATION.md](INTEGRATION.md) to integrate with your apps
- [ ] See [README.md](README.md) for full documentation

## ✨ Advanced Demo

Version with more features:

```bash
# With video recording
python3 demo_advanced.py --record

# With debug mode
python3 demo_advanced.py --debug

# Both
python3 demo_advanced.py --record --debug
```

Extra keys in demo:
- **D**: Toggle debug
- **S**: Screenshot

## 🚀 Use in Browser

Now that everything is working, you can:

1. **Control browser navigation** with Swipe Left/Right
2. **Page scrolling** with Swipe Up/Down
3. **Click buttons** with Pinch

Test on:
- Google Slides (navigation)
- YouTube (play/pause with custom gestures - coming soon)
- Any application that uses arrow keys

## 📞 Help

- `/help` - Claude Code help
- See [Troubleshooting](#troubleshooting) section
- Read [GESTURES.md](GESTURES.md) for gesture details

---

**All set? Go to [main.py](main.py) and have fun! 🎉**
