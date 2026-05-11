from pynput.keyboard import Controller, Key
from typing import Optional
from enum import Enum
import time


class KeyboardController:

    KEY_MAP = {
        "up": Key.up,
        "down": Key.down,
        "left": Key.left,
        "right": Key.right,
        "return": Key.enter,
    }

    def __init__(self, press_duration_ms: int = 50):
        self.controller = Controller()
        self.press_duration_ms = press_duration_ms
        self.last_key_press_time = {}

    def press_key(self, key_name: str, force: bool = False) -> bool:
        if key_name not in self.KEY_MAP:
            return False

        current_time = time.time()
        if not force:
            last_time = self.last_key_press_time.get(key_name, 0)
            if current_time - last_time < 0.1:
                return False

        try:
            key = self.KEY_MAP[key_name]

            self.controller.press(key)
            time.sleep(self.press_duration_ms / 1000.0)
            self.controller.release(key)

            self.last_key_press_time[key_name] = current_time
            return True

        except Exception as e:
            print(f"Error pressing key {key_name}: {e}")
            return False

    def type_text(self, text: str) -> bool:
        try:
            self.controller.type(text)
            return True
        except Exception as e:
            print(f"Error typing text: {e}")
            return False

    def release_all(self):
        for key in self.KEY_MAP.values():
            try:
                self.controller.release(key)
            except:
                pass
