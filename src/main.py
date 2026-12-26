from config.config import config
from src.screen import capture_screen
from src.modes import process
from src.backend import start, process_frame, stop
from src.instance_lock import SingleInstance
import time
import os   
import psutil   
from src.logger import logger

_process = psutil.Process(os.getpid())
_last_memory_check = time.perf_counter()


instance = SingleInstance()

if not instance.acquire():
    print("Swift Immerse is already running.")
    raise SystemExit(1)


fps = config["capture"]["fps"]
frame_interval = 1.0 / fps

print(f"Capturing screen at {fps} FPS, frame interval: {frame_interval} seconds")
print("Press Ctrl+C to stop the program.")

try:
    start()

    while True:
        frame = capture_screen()
        color = process(frame)

        process_frame(color)

        if time.perf_counter() - _last_memory_check >= 300:
             memory_mb = _process.memory_info().rss / (1024 * 1024)
             logger.debug(f"Memory: {memory_mb:.1f} MB")
             _last_memory_check = time.perf_counter()

        time.sleep(frame_interval)

except KeyboardInterrupt:
    pass

finally:
    try:
        stop()
    finally:
        instance.release()