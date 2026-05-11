import cv2
import numpy as np
from typing import Tuple, Optional


class CameraManager:

    def __init__(self, camera_index: int = 0, width: int = 1280, height: int = 720):
        self.cap = cv2.VideoCapture(camera_index)
        self.width = width
        self.height = height
        self.fps = 30

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, self.fps)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        if not self.cap.isOpened():
            raise RuntimeError("Failed to open camera. Check if it is connected.")

    def get_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        ret, frame = self.cap.read()

        if ret:
            frame = cv2.flip(frame, 1)

        return ret, frame

    def get_frame_shape(self) -> Tuple[int, int]:
        return self.height, self.width

    def release(self):
        self.cap.release()

    def __del__(self):
        self.release()
