CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30

SMOOTHING_FACTOR = 0.5

MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.5

SWIPE_THRESHOLD = 0.1

SWIPE_MIN_DISTANCE = 50

PINCH_THRESHOLD = 0.05

GESTURE_DEBOUNCE_MS = 300

KEY_PRESS_DURATION_MS = 50

KEYBOARD_DEBOUNCE_MS = 100

DRAW_LANDMARKS = True
DRAW_JOINTS = True
DRAW_SKELETON = True

OVERLAY_ALPHA = 0.3

FINGER_COLORS = {
    "thumb": (255, 0, 127),
    "index": (0, 255, 255),
    "middle": (0, 165, 255),
    "ring": (255, 0, 0),
    "pinky": (255, 127, 0),
}

PROFILES = {
    "sensitive": {
        "SWIPE_MIN_DISTANCE": 30,
        "PINCH_THRESHOLD": 0.08,
        "GESTURE_DEBOUNCE_MS": 200,
    },
    "normal": {
        "SWIPE_MIN_DISTANCE": 50,
        "PINCH_THRESHOLD": 0.05,
        "GESTURE_DEBOUNCE_MS": 300,
    },
    "conservative": {
        "SWIPE_MIN_DISTANCE": 80,
        "PINCH_THRESHOLD": 0.03,
        "GESTURE_DEBOUNCE_MS": 400,
    },
}

ACTIVE_PROFILE = "normal"


def apply_profile(profile_name: str) -> dict:
    if profile_name not in PROFILES:
        print(f"⚠️  Profile '{profile_name}' not found. Using 'normal'.")
        profile_name = "normal"

    profile = PROFILES[profile_name]
    print(f"📋 Applying profile: {profile_name}")
    print(f"   - Swipe distance: {profile['SWIPE_MIN_DISTANCE']}px")
    print(f"   - Pinch threshold: {profile['PINCH_THRESHOLD']}")
    print(f"   - Debounce: {profile['GESTURE_DEBOUNCE_MS']}ms")

    return profile
