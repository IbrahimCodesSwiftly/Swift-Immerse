import time
from src.engine import Engine
from src.instance_lock import SingleInstance

instance = SingleInstance()

if not instance.acquire():
    print("Swift Immerse is already running.")
    raise SystemExit(1)

engine = Engine()
print("Press Ctrl+C to stop the program.")

try:
    engine.start()
    while engine.is_running():
        time.sleep(0.2)
except KeyboardInterrupt:
    pass
finally:
    try:
        engine.stop()
    finally:
        instance.release()