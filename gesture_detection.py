import math
import time
from typing import Optional, Tuple
from enum import Enum
from hand_tracking import HandLandmarks


class Gesture(Enum):
    SWIPE_UP = "arrow_up"
    SWIPE_DOWN = "arrow_down"
    SWIPE_LEFT = "arrow_left"
    SWIPE_RIGHT = "arrow_right"
    PINCH = "enter"
    NONE = "none"


class GestureDetector:

    def __init__(
        self,
        swipe_threshold: float = 0.1,
        swipe_min_distance: float = 50,
        pinch_threshold: float = 0.05,
        debounce_ms: int = 300
    ):
        self.swipe_threshold = swipe_threshold
        self.swipe_min_distance = swipe_min_distance
        self.pinch_threshold = pinch_threshold
        self.debounce_ms = debounce_ms

        self.last_gesture = Gesture.NONE
        self.last_gesture_time = 0
        self.gesture_history = []
        self.max_history = 30

        self.position_history = []
        self.max_position_history = 15

    def detect(
        self,
        landmarks: HandLandmarks,
        frame_width: int,
        frame_height: int,
        velocity: Tuple[float, float]
    ) -> Gesture:
        current_time = time.time() * 1000

        hand_center = self._get_hand_center(landmarks, frame_width, frame_height)
        self.position_history.append(hand_center)
        if len(self.position_history) > self.max_position_history:
            self.position_history.pop(0)

        time_since_last = current_time - self.last_gesture_time
        if time_since_last < self.debounce_ms:
            return self.last_gesture

        if self._detect_pinch(landmarks):
            self._register_gesture(Gesture.PINCH, current_time)
            return Gesture.PINCH

        gesture = self._detect_swipe(velocity)
        if gesture != Gesture.NONE:
            self._register_gesture(gesture, current_time)
            return gesture

        return Gesture.NONE

    def _detect_pinch(self, landmarks: HandLandmarks) -> bool:
        thumb_tip = landmarks.landmarks[4]
        index_tip = landmarks.landmarks[8]

        distance = math.sqrt(
            (thumb_tip[0] - index_tip[0]) ** 2 +
            (thumb_tip[1] - index_tip[1]) ** 2
        )

        return distance < self.pinch_threshold

    def _detect_swipe(self, velocity: Tuple[float, float]) -> Gesture:
        vx, vy = velocity

        magnitude = math.sqrt(vx**2 + vy**2)

        if magnitude < self.swipe_min_distance:
            return Gesture.NONE

        norm_vx = vx / magnitude
        norm_vy = vy / magnitude

        direction_threshold = 0.5

        if norm_vy < -direction_threshold:
            return Gesture.SWIPE_UP
        elif norm_vy > direction_threshold:
            return Gesture.SWIPE_DOWN
        elif norm_vx < -direction_threshold:
            return Gesture.SWIPE_LEFT
        elif norm_vx > direction_threshold:
            return Gesture.SWIPE_RIGHT

        return Gesture.NONE

    def _get_hand_center(
        self,
        landmarks: HandLandmarks,
        frame_width: int,
        frame_height: int
    ) -> Tuple[int, int]:
        xs = [lm[0] for lm in landmarks.landmarks]
        ys = [lm[1] for lm in landmarks.landmarks]

        center_x = int(sum(xs) / len(xs) * frame_width)
        center_y = int(sum(ys) / len(ys) * frame_height)

        return center_x, center_y

    def _register_gesture(self, gesture: Gesture, current_time: float):
        self.last_gesture = gesture
        self.last_gesture_time = current_time
        self.gesture_history.append((gesture, current_time))

        if len(self.gesture_history) > self.max_history:
            self.gesture_history.pop(0)

    def get_gesture_label(self, gesture: Gesture) -> str:
        labels = {
            Gesture.SWIPE_UP: "↑ Swipe Up",
            Gesture.SWIPE_DOWN: "↓ Swipe Down",
            Gesture.SWIPE_LEFT: "← Swipe Left",
            Gesture.SWIPE_RIGHT: "→ Swipe Right",
            Gesture.PINCH: "✋ Pinch/Enter",
            Gesture.NONE: "No gesture"
        }
        return labels.get(gesture, "Unknown")

    def get_gesture_key(self, gesture: Gesture) -> Optional[str]:
        key_map = {
            Gesture.SWIPE_UP: "up",
            Gesture.SWIPE_DOWN: "down",
            Gesture.SWIPE_LEFT: "left",
            Gesture.SWIPE_RIGHT: "right",
            Gesture.PINCH: "return",
        }
        return key_map.get(gesture)

    def reset(self):
        self.position_history.clear()
        self.gesture_history.clear()
        self.last_gesture = Gesture.NONE
        self.last_gesture_time = 0
