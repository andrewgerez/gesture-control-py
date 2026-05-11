import cv2
import numpy as np
from typing import Optional, List, Tuple
from dataclasses import dataclass

try:
    from mediapipe.python import solutions as mp_solutions
    from mediapipe.framework.formats import landmark_pb2
except ImportError:
    try:
        from mediapipe import solutions as mp_solutions
        from mediapipe.framework.formats import landmark_pb2
    except ImportError as e:
        raise ImportError("MediaPipe is not installed. Run: pip install mediapipe") from e


@dataclass
class HandLandmarks:
    landmarks: List[Tuple[float, float, float]]
    handedness: str
    confidence: float


class HandTracker:

    FINGER_INDICES = {
        "thumb": [0, 1, 2, 3, 4],
        "index": [0, 5, 6, 7, 8],
        "middle": [0, 9, 10, 11, 12],
        "ring": [0, 13, 14, 15, 16],
        "pinky": [0, 17, 18, 19, 20],
    }

    FINGER_COLORS = {
        "thumb": (255, 0, 127),
        "index": (0, 255, 255),
        "middle": (0, 165, 255),
        "ring": (255, 0, 0),
        "pinky": (255, 127, 0),
    }

    def __init__(self, smoothing_factor: float = 0.5, min_detection_confidence: float = 0.7):
        self.hands = mp_solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=0.5
        )
        self.mp_hands = mp_solutions.hands

        self.smoothing_factor = smoothing_factor
        self.previous_landmarks = None
        self.frame_width = None
        self.frame_height = None

    def detect(self, frame: np.ndarray) -> Optional[HandLandmarks]:
        self.frame_height, self.frame_width = frame.shape[:2]
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        results = self.hands.process(rgb_frame)

        if not results.multi_hand_landmarks or not results.multi_handedness:
            self.previous_landmarks = None
            return None

        landmarks = results.multi_hand_landmarks[0]
        handedness = results.multi_handedness[0].classification[0].label
        confidence = results.multi_handedness[0].classification[0].score

        landmark_coords = [
            (lm.x, lm.y, lm.z) for lm in landmarks.landmark
        ]

        if self.previous_landmarks is not None:
            landmark_coords = self._smooth_landmarks(
                landmark_coords,
                self.previous_landmarks
            )

        self.previous_landmarks = landmark_coords

        return HandLandmarks(
            landmarks=landmark_coords,
            handedness=handedness,
            confidence=confidence
        )

    def _smooth_landmarks(
        self,
        current: List[Tuple[float, float, float]],
        previous: List[Tuple[float, float, float]]
    ) -> List[Tuple[float, float, float]]:
        smoothed = []
        for curr, prev in zip(current, previous):
            x = prev[0] * self.smoothing_factor + curr[0] * (1 - self.smoothing_factor)
            y = prev[1] * self.smoothing_factor + curr[1] * (1 - self.smoothing_factor)
            z = prev[2] * self.smoothing_factor + curr[2] * (1 - self.smoothing_factor)
            smoothed.append((x, y, z))
        return smoothed

    def get_finger_positions(self, landmarks: HandLandmarks) -> dict:
        finger_positions = {}
        for finger_name, indices in self.FINGER_INDICES.items():
            coords = [landmarks.landmarks[i] for i in indices]
            finger_positions[finger_name] = coords
        return finger_positions

    def draw_landmarks(
        self,
        frame: np.ndarray,
        landmarks: HandLandmarks,
        draw_joints: bool = True,
        draw_skeleton: bool = True
    ) -> np.ndarray:
        h, w = frame.shape[:2]
        overlay = frame.copy()

        pixels = [
            (int(lm[0] * w), int(lm[1] * h))
            for lm in landmarks.landmarks
        ]

        if draw_skeleton:
            connections = self.mp_hands.HAND_CONNECTIONS
            for connection in connections:
                start, end = connection
                pt1, pt2 = pixels[start], pixels[end]

                finger_name = self._get_finger_by_landmark(start)
                color = self.FINGER_COLORS.get(finger_name, (100, 100, 100))

                cv2.line(frame, pt1, pt2, color, 3)
                cv2.line(overlay, pt1, pt2, color, 3)

        if draw_joints:
            for i, pixel in enumerate(pixels):
                finger_name = self._get_finger_by_landmark(i)
                color = self.FINGER_COLORS.get(finger_name, (100, 100, 100))

                cv2.circle(overlay, pixel, 8, color, -1)
                cv2.circle(frame, pixel, 5, color, -1)
                cv2.circle(frame, pixel, 4, (255, 255, 255), 1)

        alpha = 0.3
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

        return frame

    def _get_finger_by_landmark(self, landmark_idx: int) -> str:
        for finger_name, indices in self.FINGER_INDICES.items():
            if landmark_idx in indices:
                return finger_name
        return "unknown"

    def get_hand_center(self, landmarks: HandLandmarks) -> Tuple[int, int]:
        xs = [lm[0] for lm in landmarks.landmarks]
        ys = [lm[1] for lm in landmarks.landmarks]

        center_x = int(sum(xs) / len(xs) * self.frame_width)
        center_y = int(sum(ys) / len(ys) * self.frame_height)

        return center_x, center_y

    def get_hand_velocity(
        self,
        landmarks: HandLandmarks,
        previous_landmarks: Optional[HandLandmarks]
    ) -> Tuple[float, float]:
        if previous_landmarks is None:
            return 0.0, 0.0

        curr_x = sum(lm[0] for lm in landmarks.landmarks) / len(landmarks.landmarks)
        curr_y = sum(lm[1] for lm in landmarks.landmarks) / len(landmarks.landmarks)

        prev_x = sum(lm[0] for lm in previous_landmarks.landmarks) / len(previous_landmarks.landmarks)
        prev_y = sum(lm[1] for lm in previous_landmarks.landmarks) / len(previous_landmarks.landmarks)

        vx = (curr_x - prev_x) * self.frame_width
        vy = (curr_y - prev_y) * self.frame_height

        return vx, vy

    def release(self):
        self.hands.close()
