#!/usr/bin/env python3

import cv2
import numpy as np
import time
import sys
from camera import CameraManager
from hand_tracking import HandTracker
from gesture_detection import GestureDetector, Gesture
from keyboard_controller import KeyboardController


class GestureControlApp:

    def __init__(self):
        print("🚀 Initializing Gesture Control...")

        self.camera = CameraManager(width=1280, height=720)
        self.hand_tracker = HandTracker(smoothing_factor=0.5)
        self.gesture_detector = GestureDetector(
            swipe_threshold=0.1,
            swipe_min_distance=50,
            pinch_threshold=0.05,
            debounce_ms=300
        )
        self.keyboard = KeyboardController(press_duration_ms=50)

        self.running = True
        self.paused = False
        self.fps = 0
        self.frame_count = 0
        self.start_time = time.time()
        self.last_landmarks = None

        print("✓ All modules initialized")
        print("📹 Press SPACE to pause, ESC to exit\n")

    def run(self):
        try:
            while self.running:
                ret, frame = self.camera.get_frame()

                if not ret:
                    print("❌ Failed to capture frame")
                    break

                if not self.paused:
                    self._process_frame(frame)

                self._draw_ui(frame)

                cv2.imshow("Gesture Control - CV Debug Tool", frame)

                self._handle_input()

                self._update_fps()

        except KeyboardInterrupt:
            print("\n⏹️  User interrupt")
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self._cleanup()

    def _process_frame(self, frame: np.ndarray):
        landmarks = self.hand_tracker.detect(frame)

        if landmarks is None:
            self.last_landmarks = None
            return

        frame = self.hand_tracker.draw_landmarks(frame, landmarks)

        vx, vy = self.hand_tracker.get_hand_velocity(landmarks, self.last_landmarks)

        h, w = frame.shape[:2]
        gesture = self.gesture_detector.detect(landmarks, w, h, (vx, vy))

        if gesture != Gesture.NONE:
            self._execute_gesture(gesture)

        self.last_landmarks = landmarks

    def _draw_ui(self, frame: np.ndarray):
        h, w = frame.shape[:2]
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        thickness = 2
        color_accent = (0, 255, 200)

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 120), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

        fps_text = f"FPS: {self.fps:.1f}"
        cv2.putText(frame, fps_text, (20, 40), font, font_scale, color_accent, thickness)

        status_text = "PAUSED" if self.paused else "ACTIVE"
        status_color = (100, 100, 255) if self.paused else (0, 255, 0)
        cv2.putText(frame, f"Status: {status_text}", (20, 80), font, font_scale, status_color, thickness)

        if self.gesture_detector.last_gesture != Gesture.NONE:
            gesture_text = self.gesture_detector.get_gesture_label(
                self.gesture_detector.last_gesture
            )
            cv2.putText(frame, f"Gesture: {gesture_text}", (w - 350, 40), font, font_scale, color_accent, thickness)

        instruction_y = h - 20
        instructions = [
            "SPACE: Pause | ESC: Exit | C: Reset",
        ]
        for i, instruction in enumerate(instructions):
            y = instruction_y - (i * 25)
            cv2.putText(frame, instruction, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)

    def _execute_gesture(self, gesture: Gesture):
        key = self.gesture_detector.get_gesture_key(gesture)
        label = self.gesture_detector.get_gesture_label(gesture)

        if key:
            success = self.keyboard.press_key(key)
            status = "✓" if success else "✗"
            print(f"{status} {label} → {key}")

    def _handle_input(self):
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            self.running = False
        elif key == ord(' '):
            self.paused = not self.paused
            print(f"⏸️  {'Paused' if self.paused else 'Resumed'}")
        elif key == ord('c') or key == ord('C'):
            self.gesture_detector.reset()
            self.last_landmarks = None
            print("🔄 Detector reset")

    def _update_fps(self):
        self.frame_count += 1
        elapsed = time.time() - self.start_time

        if elapsed >= 1.0:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.start_time = time.time()

    def _cleanup(self):
        print("\n🧹 Cleaning up resources...")
        self.keyboard.release_all()
        self.hand_tracker.release()
        self.camera.release()
        cv2.destroyAllWindows()
        print("✓ Application closed")


def main():
    app = GestureControlApp()
    app.run()


if __name__ == "__main__":
    main()
