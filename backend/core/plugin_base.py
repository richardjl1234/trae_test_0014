from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from .logging import Logger

class PluginBase(ABC):
    def __init__(self):
        self._name = self.__class__.__name__
        self._version = "1.0.0"
        self._description = ""
        self._logger = Logger.get_plugin_logger(self._name)
        self._state = "stopped"
        self._config = {}

    @property
    def name(self) -> str:
        return self._name

    @property
    def version(self) -> str:
        return self._version

    @property
    def description(self) -> str:
        return self._description

    @property
    def state(self) -> str:
        return self._state

    @property
    def config(self) -> Dict[str, Any]:
        return self._config

    @config.setter
    def config(self, config: Dict[str, Any]):
        self._config = config

    @abstractmethod
    def on_load(self):
        pass

    @abstractmethod
    def on_start(self):
        pass

    @abstractmethod
    def on_stop(self):
        pass

    @abstractmethod
    def on_unload(self):
        pass

    def load(self):
        self._state = "loading"
        try:
            self.on_load()
            self._state = "loaded"
            self._logger.info(f"Plugin '{self._name}' loaded successfully")
        except Exception as e:
            self._state = "error"
            self._logger.error(f"Failed to load plugin '{self._name}': {e}")
            raise

    def start(self):
        if self._state not in ["loaded", "stopped"]:
            raise RuntimeError(f"Cannot start plugin '{self._name}' from state '{self._state}'")
        self._state = "starting"
        try:
            self.on_start()
            self._state = "running"
            self._logger.info(f"Plugin '{self._name}' started successfully")
        except Exception as e:
            self._state = "error"
            self._logger.error(f"Failed to start plugin '{self._name}': {e}")
            raise

    def stop(self):
        if self._state != "running":
            raise RuntimeError(f"Cannot stop plugin '{self._name}' from state '{self._state}'")
        self._state = "stopping"
        try:
            self.on_stop()
            self._state = "stopped"
            self._logger.info(f"Plugin '{self._name}' stopped successfully")
        except Exception as e:
            self._state = "error"
            self._logger.error(f"Failed to stop plugin '{self._name}': {e}")
            raise

    def unload(self):
        if self._state == "running":
            self.stop()
        self._state = "unloading"
        try:
            self.on_unload()
            self._state = "unloaded"
            self._logger.info(f"Plugin '{self._name}' unloaded successfully")
        except Exception as e:
            self._state = "error"
            self._logger.error(f"Failed to unload plugin '{self._name}': {e}")
            raise