import threading
import time
from backend.core.plugin_base import PluginBase

class TimerPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self._version = "1.0.0"
        self._description = "A timer plugin that logs every 5 seconds"
        self._thread = None
        self._running = False

    def on_load(self):
        self._logger.info("TimerPlugin loaded")

    def on_start(self):
        self._logger.info("TimerPlugin started - will log every 5 seconds")
        self._running = True
        self._thread = threading.Thread(target=self._timer_loop, daemon=True)
        self._thread.start()

    def _timer_loop(self):
        count = 0
        while self._running:
            count += 1
            self._logger.info(f"Timer tick #{count}")
            time.sleep(5)

    def on_stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=1)
        self._logger.info("TimerPlugin stopped")

    def on_unload(self):
        if self._running:
            self.on_stop()
        self._logger.info("TimerPlugin unloaded")