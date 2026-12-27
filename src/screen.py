import threading
import cv2
import numpy as np
import mss

_local = threading.local()

_CAPTURE_WIDTH = 640
_CAPTURE_HEIGHT = 360


def capture_screen():
    '''Capture and downscale the primary screen.'''

    if not hasattr(_local, "sct"):
        _local.sct = mss.mss()

    screenshot = _local.sct.grab(_local.sct.monitors[1])

    frame = np.asarray(screenshot)

    frame = cv2.resize(
        frame,
        (_CAPTURE_WIDTH, _CAPTURE_HEIGHT),
        interpolation=cv2.INTER_AREA
    )

    # Remove alpha channel.
    frame = frame[:, :, :3]

    return frame