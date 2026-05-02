from backend.core.plugin_base import PluginBase

class HelloWorldPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self._version = "1.0.0"
        self._description = "A simple hello world plugin that logs messages"
        self._counter = 0

    def on_load(self):
        self._logger.info("HelloWorldPlugin loaded")

    def on_start(self):
        self._logger.info("HelloWorldPlugin started")
        self._counter = 0

    def on_stop(self):
        self._logger.info(f"HelloWorldPlugin stopped. Counter: {self._counter}")

    def on_unload(self):
        self._logger.info("HelloWorldPlugin unloaded")