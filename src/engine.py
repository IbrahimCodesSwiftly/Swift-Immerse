import os
import threading
import time
import psutil
from config.config import config
from src.screen import capture_screen
from src.modes import process
from src.backend import start, process_frame, stop
from src.logger import logger


class Engine:
    '''Runs screen syncing in a background thread.'''

    def __init__(self):
        self._stop_event = threading.Event()
        self._thread = None
        self.error = None
        self.connected = False

    def start(self):
        if self.is_running():
            return
        self._stop_event.clear()
        self.error = None
        self.connected = False
        self._thread = threading.Thread(target=self._run)
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join()

    def request_stop(self):
        '''Ask the engine to stop without waiting for it.'''
        self._stop_event.set()

    def is_running(self):
        return self._thread is not None and self._thread.is_alive()

    def _run(self):
        interval = 1.0 / config["capture"]["fps"]
        process_info = psutil.Process(os.getpid())
        last_memory_check = time.perf_counter()

        try:
            if not start(self._stop_event):
                return
            self.connected = True
            
            while not self._stop_event.is_set():
                process_frame(process(capture_screen()))

                if time.perf_counter() - last_memory_check >= 300:
                    memory_mb = process_info.memory_info().rss / (1024 * 1024)
                    logger.debug(f"Memory: {memory_mb:.1f} MB")
                    last_memory_check = time.perf_counter()

                self._stop_event.wait(interval)

        except Exception as e:
            self.error = e
            logger.exception("Engine stopped because of an error")

        finally:
            stop()