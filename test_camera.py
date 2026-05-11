#!/usr/bin/env python3

import cv2
import sys


def test_camera():
    print("🔍 Testing camera...")
    print("")

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Camera not found!")
        print("")
        print("Possible solutions:")
        print("1. Check if camera is connected")
        print("2. On Linux, use: ls /dev/video*")
        print("3. Try another camera index (1, 2, etc)")
        return False

    print("✓ Camera detected!")
    print("")

    print("📹 Capturing frames...")
    for i in range(5):
        ret, frame = cap.read()
        if not ret:
            print(f"❌ Failed to capture frame {i+1}")
            cap.release()
            return False
        print(f"✓ Frame {i+1} captured ({frame.shape})")

    print("")
    print("✓ Camera is working!")
    print("")

    print("👁️  Displaying live frame (press any key to exit)...")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(
            frame,
            "Camera Test - Press any key to exit",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.imshow("Camera Test", frame)

        if cv2.waitKey(1) != -1:
            break

    cap.release()
    cv2.destroyAllWindows()

    return True


def test_imports():
    print("📦 Testing dependencies...")
    print("")

    dependencies = {
        "cv2": "OpenCV",
        "mediapipe": "MediaPipe",
        "pynput": "pynput",
        "numpy": "NumPy"
    }

    all_ok = True
    for module, name in dependencies.items():
        try:
            __import__(module)
            print(f"✓ {name}")
        except ImportError:
            print(f"❌ {name} - Not installed")
            all_ok = False

    print("")
    return all_ok


def main():
    print("=" * 60)
    print("🎮 GESTURE CONTROL - ENVIRONMENT TEST")
    print("=" * 60)
    print("")

    if not test_imports():
        print("❌ Some dependencies are missing.")
        print("Run: pip install -r requirements.txt")
        sys.exit(1)

    print("")
    print("-" * 60)
    print("")

    if not test_camera():
        print("❌ Camera is not working.")
        sys.exit(1)

    print("")
    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print("")
    print("Now you can run: python main.py")
    print("")


if __name__ == "__main__":
    main()
