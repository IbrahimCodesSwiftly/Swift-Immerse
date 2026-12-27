import threading
import time
from src.colors import bgr_to_hsv, has_significant_color_change, is_white, is_black
from src.bulb import set_power, reconnect
from src.smoothing import smooth_color
from src.bulb.worker import start as start_worker
from src.bulb.worker import stop as stop_worker
from src.bulb.worker import set_state

target_color = None
output_color = None
current_mode = None
white_brightness = 0
WHITE_BRIGHTNESS_STEP = 50  # out of 1000
CONNECT_TIMEOUT = 300  # seconds
CONNECT_RETRY_DELAY = 5  # seconds

def _connect(stop_event):
    '''Try to power on the bulb until success, timeout or cancellation.'''
    deadline = time.monotonic() + CONNECT_TIMEOUT

    while not stop_event.is_set():
        try:
            if set_power(True):
                return True
        except Exception as e:
            print(f"Connection attempt failed: {e}")

        if time.monotonic() >= deadline:
            return False

        print(f"Bulb not reachable, retrying in {CONNECT_RETRY_DELAY}s...")
        if stop_event.wait(CONNECT_RETRY_DELAY):
            return False

        try:
            reconnect()
        except Exception:
            pass  # reconnect() already logs the error

    return False

def start(stop_event=None):
    '''Connect and start the worker. Returns False if cancelled.'''

    global target_color, output_color, current_mode

    target_color = None
    output_color = None
    current_mode = None
    stop_event = stop_event or threading.Event()

    print("Starting Swift Immerse...")
    if not _connect(stop_event):
        if stop_event.is_set():
            return False
        raise RuntimeError(f"Could not connect to bulb after {CONNECT_TIMEOUT} seconds.")

    start_worker()
    return True

def process_frame(average_color):
    '''Process a single frame of the screen capture.'''

    global target_color, output_color, current_mode, white_brightness

    current_color = bgr_to_hsv(average_color)

    if target_color is None:
        target_color = current_color
        output_color = current_color

    if has_significant_color_change(current_color, target_color):
        target_color = current_color

    output_color = smooth_color(output_color, target_color)
    h, s, v = output_color

    if is_white(current_color, currently_white=(current_mode == "white")):
        if current_mode != "white" or abs(v - white_brightness) >= WHITE_BRIGHTNESS_STEP:
            set_state("white", v)
            white_brightness = v
            current_mode = "white"

    elif is_black(current_color):
        if current_mode != "black":
            set_state("color", (0, 0, 0))  # Set to black
            current_mode = "black"

    else:
        set_state("color", (h, s, v))
        current_mode = "color"

def stop():
    '''Stop the Swift Immerse program.'''
    print("\nStopping Swift Immerse...")

    stop_worker()

    print("Turning off bulb...")
    power_success = set_power(False)

    if power_success:
        print("Bulb turned off.")
    else:
        print("Failed to turn off bulb.")
