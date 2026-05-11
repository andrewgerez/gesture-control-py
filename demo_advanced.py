#!/usr/bin/env python3

import cv2
import numpy as np
import time
import json
from datetime import datetime
from camera import CameraManager
from hand_tracking import HandTracker
from gesture_detection import GestureDetector, Gesture
from keyboard_controller import KeyboardController
import config


class AdvancedGestureApp:

    def __init__(self, record_video=False, debug_mode=False):
        print("🚀 Initializing Gesture Control Advanced...")

        self.camera = CameraManager()
        self.hand_tracker = HandTracker(smoothing_factor=config.SMOOTHING_FACTOR)
        self.gesture_detector = GestureDetector(
            swipe_threshold=config.SWIPE_THRESHOLD,
            swipe_min_distance=config.SWIPE_MIN_DISTANCE,
            pinch_threshold=config.PINCH_THRESHOLD,
            debounce_ms=config.GESTURE_DEBOUNCE_MS
        )
        self.keyboard = KeyboardController()

        self.debug_mode = debug_mode
        self.record_video = record_video

        self.stats = {
            'total_frames': 0,
            'total_gestures': 0,
            'gestures_by_type': {},
            'fps': 0,
            'uptime': 0,
        }

        self.running = True
        self.paused = False
        self.show_skeleton = True
        self.show_joints = True

        if record_video:
            self._init_video_writer()

        self.start_time = time.time()
        self.frame_count = 0
        self.last_landmarks = None

        print("✓ Initialization completed")

    def _init_video_writer(self):
        h, w = self.camera.get_frame_shape()
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"gesture_control_{timestamp}.mp4"

        self.video_writer = cv2.VideoWriter(filename, fourcc, 30.0, (w, h))
        print(f"📹 Recording started: {filename}")

    def run(self):
        try:
            while self.running:
                ret, frame = self.camera.get_frame()
                if not ret:
                    break

                if not self.paused:
                    self._process_frame(frame)

                self._draw_ui(frame)

                if self.record_video:
                    self.video_writer.write(frame)

                cv2.imshow("Gesture Control Advanced", frame)
                self._handle_input()
                self._update_stats()

        except KeyboardInterrupt:
            print("\n⏹️  User interrupt")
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
            self.stats['total_gestures'] += 1
            gesture_name = gesture.value
            self.stats['gestures_by_type'][gesture_name] = \
                self.stats['gestures_by_type'].get(gesture_name, 0) + 1

            if self.debug_mode:
                print(f"DEBUG: Gesture detected: {gesture_name}")

        self.last_landmarks = landmarks

    def _draw_ui(self, frame: np.ndarray):
        h, w = frame.shape[:2]
        font = cv2.FONT_HERSHEY_SIMPLEX
        thickness = 2

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 180), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

        y_offset = 30
        info_lines = [
            (f"FPS: {self.stats['fps']:.1f}", (0, 255, 200)),
            (f"Frames: {self.stats['total_frames']}", (200, 200, 255)),
            (f"Gestures: {self.stats['total_gestures']}", (100, 255, 100)),
            (f"Uptime: {self.stats['uptime']:.1f}s", (255, 200, 100)),
            (f"Status: {'PAUSED' if self.paused else 'ACTIVE'}",
             (100, 100, 255) if self.paused else (0, 255, 0)),
        ]

        for text, color in info_lines:
            cv2.putText(frame, text, (20, y_offset), font, 0.6, color, thickness)
            y_offset += 30

        if self.stats['gestures_by_type']:
            y_offset = h - 100
            cv2.putText(frame, "Detected Gestures:", (20, y_offset),
                       font, 0.6, (200, 200, 200), thickness)
            y_offset += 30

            for gesture_name, count in self.stats['gestures_by_type'].items():
                cv2.putText(frame, f"  {gesture_name}: {count}",
                           (20, y_offset), font, 0.5, (150, 255, 150), 1)
                y_offset += 25

    def _execute_gesture(self, gesture: Gesture):
        key = self.gesture_detector.get_gesture_key(gesture)
        if key:
            self.keyboard.press_key(key)

    def _handle_input(self):
        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            self.running = False
        elif key == ord(' '):
            self.paused = not self.paused
        elif key == ord('d') or key == ord('D'):
            self.debug_mode = not self.debug_mode
            print(f"🔍 Debug: {'ON' if self.debug_mode else 'OFF'}")
        elif key == ord('s') or key == ord('S'):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"
            print(f"📸 Screenshot: {filename}")
        elif key == ord('c') or key == ord('C'):
            self._calibrate()

    def _calibrate(self):
        print("\n🔧 Calibration Mode Started")
        print("Follow the on-screen instructions...")

        for _ in range(5):
            ret, frame = self.camera.get_frame()
            if not ret:
                break

            landmarks = self.hand_tracker.detect(frame)
            if landmarks:
                thumb = landmarks.landmarks[4]
                index = landmarks.landmarks[8]

                distance = ((thumb[0] - index[0])**2 + (thumb[1] - index[1])**2)**0.5

                cv2.putText(frame, f"Pinch Distance: {distance:.3f}",
                           (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(frame, f"Threshold: {self.gesture_detector.pinch_threshold:.3f}",
                           (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("Gesture Control Advanced", frame)
            cv2.waitKey(200)

        print("✓ Calibration completed")

    def _update_stats(self):
        self.stats['total_frames'] += 1

        elapsed = time.time() - self.start_time
        self.stats['uptime'] = elapsed

        if elapsed >= 1.0:
            self.stats['fps'] = self.stats['total_frames'] / elapsed
            self.stats['total_frames'] = 0
            self.start_time = time.time()

    def save_stats(self, filename="stats.json"):
        with open(filename, 'w') as f:
            json.dump(self.stats, f, indent=2)
        print(f"📊 Statistics saved: {filename}")

    def _cleanup(self):
        if self.record_video:
            self.video_writer.release()
            print("✓ Video finished")

        self.save_stats()
        self.keyboard.release_all()
        self.hand_tracker.release()
        self.camera.release()
        cv2.destroyAllWindows()
        print("✓ Application closed")


def main():
    import sys

    record = '--record' in sys.argv
    debug = '--debug' in sys.argv

    app = AdvancedGestureApp(record_video=record, debug_mode=debug)
    app.run()


if __name__ == "__main__":
    main()
