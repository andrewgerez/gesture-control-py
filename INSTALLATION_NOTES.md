# 📝 Installation Notes - Gesture Control

Important notes about installation and setup.

## ✅ Installation Status

If you're here, installation was **successful** ✓

### Verify Installation

```bash
# Check all dependencies
source venv/bin/activate
python3 -c "from hand_tracking import HandTracker; from gesture_detection import GestureDetector; from keyboard_controller import KeyboardController; print('✓ All modules imported')"
```

## 🎥 Camera

### Check Camera

```bash
# List available cameras (Linux)
ls -la /dev/video*

# Test if camera works
python3 test_camera.py
```

### If Camera Not Detected

**Linux:**
```bash
# Grant user permission
sudo usermod -aG video $USER

# Logout and login again for changes to take effect
logout
# Or restart the terminal
```

**macOS:**
```bash
# Permissions usually granted automatically
# If not working, go to:
# System Preferences → Security & Privacy → Camera
# And grant permission to Terminal
```

**Windows:**
```bash
# Check if camera is enabled:
# Settings → Privacy & Security → Camera
```

## 🔧 MediaPipe

### Installed Version

```bash
source venv/bin/activate
python3 -c "import mediapipe; print(mediapipe.__version__)"
```

### If Import Error

**Solution 1: Reinstall MediaPipe**
```bash
source venv/bin/activate
pip uninstall mediapipe -y
pip install mediapipe==0.10.13
```

**Solution 2: Use Latest Version**
```bash
pip install mediapipe --upgrade
```

## 🐍 Python Version

Check Python version:
```bash
python3 --version  # Should be 3.11+
```

If using Python < 3.11, some features may not work.

## 🎬 First Use

1. **Activate virtual environment**
   ```bash
   source venv/bin/activate
   ```

2. **Test camera**
   ```bash
   python3 test_camera.py
   ```

3. **Run application**
   ```bash
   python3 main.py
   ```

4. **If you encounter module not found error**
   ```bash
   # Make sure you're in the correct directory
   cd /home/andrew/Desktop/agsoftware/inovation/gesture-controll-py
   python3 main.py
   ```

## 📦 Installed Dependencies

```
opencv-python      - Video capture and processing
mediapipe          - AI-powered hand detection
pynput             - Keyboard event emission
numpy              - Numerical processing
```

Exact versions in `requirements.txt`

## 🖥️ System Requirements

| Requirement | Minimum | Recommended |
|-------------|---------|------------|
| Python | 3.11 | 3.12+ |
| RAM | 4GB | 8GB+ |
| CPU | Dual Core | i5+/Ryzen 5+ |
| Camera | USB | Builtin (better FPS) |
| Connection | None | - |

## ⚡ Troubleshooting

### Issue: `ModuleNotFoundError`

```
❌ ModuleNotFoundError: No module named 'mediapipe'
```

**Solution:**
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Camera not found

```
❌ RuntimeError: Failed to open camera
```

**Solution:**
1. Check if camera is connected
2. Test with: `python3 test_camera.py`
3. Linux: `sudo usermod -aG video $USER`
4. Logout and login again

### Issue: Very low FPS

**Cause:** Insufficient hardware or heavy processing

**Solution:**
```python
# In config.py:
CAMERA_WIDTH = 640      # Reduce resolution
CAMERA_HEIGHT = 480
SMOOTHING_FACTOR = 0.3  # Less smoothing
```

### Issue: Gestures not working

**Solution:**
1. Check lighting (important!)
2. Read [GESTURES.md](GESTURES.md)
3. Run `python3 demo_advanced.py --debug`
4. Adjust sensitivity in `config.py`

## 🔄 Update Code

If you make changes to Python files:

```bash
# Reload modules (without restarting)
source venv/bin/activate
python3 -c "import importlib; import main"

# Or simply re-run
python3 main.py
```

## 🗑️ Clean Environment

If something goes wrong, clean everything:

```bash
# Remove venv
rm -rf venv

# Reinstall
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[README.md](README.md)** - Full documentation
- **[GESTURES.md](GESTURES.md)** - Gesture details
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Understand how it works
- **[INTEGRATION.md](INTEGRATION.md)** - Integrate with other apps

## ✨ Next Steps

1. ✅ Dependencies installed
2. ✅ Code tested and working
3. → **Next:** Connect camera and run `python3 main.py`

---

**All good? Go to [QUICKSTART.md](QUICKSTART.md)!** 🚀
