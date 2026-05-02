from backend.core.plugin_base import PluginBase
from backend.core.event_system import EventSystem

class EventDemoPlugin(PluginBase):
    def __init__(self):
        super().__init__()
        self._version = "1.0.1"
        self._description = "Demonstrates event system integration"
        self._event_system = EventSystem()
        self._handler = None

    def on_load(self):
        self._handler = lambda name: self._logger.info(f"Event received: plugin.{name} loaded")
        self._event_system.on('plugin.loaded', self._handler)
        self._logger.info("EventDemoPlugin loaded - subscribed to plugin.loaded events")

    def on_start(self):
        self._logger.info("EventDemoPlugin started")
        self._event_system.emit('plugin.loaded', 'event_demo')

    def on_stop(self):
        self._logger.info("EventDemoPlugin stopped")

    def on_unload(self):
        if self._handler:
            self._event_system.off('plugin.loaded', self._handler)
        self._logger.info("EventDemoPlugin unloaded - unsubscribed from events")