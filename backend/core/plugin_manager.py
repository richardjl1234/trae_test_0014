import os
import importlib
import importlib.util
import sys
from typing import Dict, List, Any, Optional
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from .plugin_base import PluginBase
from .config import Config
from .logging import Logger
from .event_system import EventSystem

class PluginChangeHandler(FileSystemEventHandler):
    def __init__(self, plugin_manager):
        self._plugin_manager = plugin_manager

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith('.py'):
            plugin_name = os.path.basename(event.src_path)[:-3]
            self._plugin_manager._logger.info(f"New plugin detected: {plugin_name}")
            self._plugin_manager.scan_plugins()

    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith('.py'):
            plugin_name = os.path.basename(event.src_path)[:-3]
            self._plugin_manager._logger.info(f"Plugin modified: {plugin_name}")
            self._plugin_manager.hot_reload_plugin(plugin_name)

    def on_deleted(self, event):
        if not event.is_directory and event.src_path.endswith('.py'):
            plugin_name = os.path.basename(event.src_path)[:-3]
            self._plugin_manager._logger.info(f"Plugin deleted: {plugin_name}")
            self._plugin_manager.unload_plugin(plugin_name)

class PluginManager:
    def __init__(self, event_system: EventSystem):
        self._plugins: Dict[str, PluginBase] = {}
        self._event_system = event_system
        self._config = Config()
        self._logger = Logger.get_logger('plugin_manager')
        self._observer = None
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        self._plugin_dir = os.path.join(base_dir, self._config.get('plugin.directory', 'backend/plugins'))
        
        self._event_system.on('plugin.loaded', self._on_plugin_loaded)
        self._event_system.on('plugin.unloaded', self._on_plugin_unloaded)
        self._event_system.on('plugin.started', self._on_plugin_started)
        self._event_system.on('plugin.stopped', self._on_plugin_stopped)

    def _on_plugin_loaded(self, plugin_name):
        self._logger.info(f"Plugin loaded event: {plugin_name}")

    def _on_plugin_unloaded(self, plugin_name):
        self._logger.info(f"Plugin unloaded event: {plugin_name}")

    def _on_plugin_started(self, plugin_name):
        self._logger.info(f"Plugin started event: {plugin_name}")

    def _on_plugin_stopped(self, plugin_name):
        self._logger.info(f"Plugin stopped event: {plugin_name}")

    def _import_plugin(self, plugin_name: str) -> Optional[PluginBase]:
        plugin_path = os.path.join(self._plugin_dir, f"{plugin_name}.py")
        if not os.path.exists(plugin_path):
            self._logger.error(f"Plugin file not found: {plugin_path}")
            return None

        spec = importlib.util.spec_from_file_location(plugin_name, plugin_path)
        if spec is None:
            self._logger.error(f"Failed to create spec for plugin: {plugin_name}")
            return None

        if plugin_name in sys.modules:
            del sys.modules[plugin_name]

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        for name in dir(module):
            obj = getattr(module, name)
            if isinstance(obj, type) and issubclass(obj, PluginBase) and obj != PluginBase:
                try:
                    plugin_instance = obj()
                    plugin_instance._name = plugin_name
                    return plugin_instance
                except Exception as e:
                    self._logger.error(f"Failed to instantiate plugin '{plugin_name}': {e}")
                    return None

        self._logger.error(f"No PluginBase subclass found in {plugin_name}")
        return None

    def load_plugin(self, plugin_name: str) -> bool:
        if plugin_name in self._plugins:
            self._logger.warning(f"Plugin '{plugin_name}' is already loaded")
            return False

        plugin = self._import_plugin(plugin_name)
        if plugin is None:
            return False

        try:
            plugin.load()
            self._plugins[plugin_name] = plugin
            self._event_system.emit('plugin.loaded', plugin_name)
            return True
        except Exception as e:
            self._logger.error(f"Failed to load plugin '{plugin_name}': {e}")
            return False

    def unload_plugin(self, plugin_name: str) -> bool:
        if plugin_name not in self._plugins:
            self._logger.warning(f"Plugin '{plugin_name}' is not loaded")
            return False

        plugin = self._plugins[plugin_name]
        try:
            plugin.unload()
            del self._plugins[plugin_name]
            self._event_system.emit('plugin.unloaded', plugin_name)
            return True
        except Exception as e:
            self._logger.error(f"Failed to unload plugin '{plugin_name}': {e}")
            return False

    def start_plugin(self, plugin_name: str) -> bool:
        if plugin_name not in self._plugins:
            self._logger.warning(f"Plugin '{plugin_name}' is not loaded")
            return False

        plugin = self._plugins[plugin_name]
        try:
            plugin.start()
            self._event_system.emit('plugin.started', plugin_name)
            return True
        except Exception as e:
            self._logger.error(f"Failed to start plugin '{plugin_name}': {e}")
            return False

    def stop_plugin(self, plugin_name: str) -> bool:
        if plugin_name not in self._plugins:
            self._logger.warning(f"Plugin '{plugin_name}' is not loaded")
            return False

        plugin = self._plugins[plugin_name]
        try:
            plugin.stop()
            self._event_system.emit('plugin.stopped', plugin_name)
            return True
        except Exception as e:
            self._logger.error(f"Failed to stop plugin '{plugin_name}': {e}")
            return False

    def hot_reload_plugin(self, plugin_name: str) -> bool:
        self._logger.info(f"Hot reloading plugin: {plugin_name}")
        if plugin_name in self._plugins:
            plugin = self._plugins[plugin_name]
            was_running = plugin.state == "running"
            self.unload_plugin(plugin_name)
        
        success = self.load_plugin(plugin_name)
        if success and was_running:
            success = self.start_plugin(plugin_name)
        
        return success

    def scan_plugins(self) -> List[str]:
        plugins_found = []
        if not os.path.exists(self._plugin_dir):
            os.makedirs(self._plugin_dir, exist_ok=True)
            return plugins_found

        for filename in os.listdir(self._plugin_dir):
            if filename.endswith('.py') and not filename.startswith('_'):
                plugin_name = filename[:-3]
                plugins_found.append(plugin_name)
                if self._config.get('plugin.auto_load', True) and plugin_name not in self._plugins:
                    self.load_plugin(plugin_name)

        return plugins_found

    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        if plugin_name not in self._plugins:
            return None

        plugin = self._plugins[plugin_name]
        return {
            'name': plugin.name,
            'version': plugin.version,
            'description': plugin.description,
            'state': plugin.state,
            'config': plugin.config
        }

    def get_all_plugins_info(self) -> List[Dict[str, Any]]:
        return [self.get_plugin_info(name) for name in self._plugins]

    def start_watching(self):
        if self._observer is not None:
            return

        event_handler = PluginChangeHandler(self)
        self._observer = Observer()
        self._observer.schedule(event_handler, self._plugin_dir, recursive=False)
        self._observer.start()
        self._logger.info(f"Started watching plugin directory: {self._plugin_dir}")

    def stop_watching(self):
        if self._observer is not None:
            self._observer.stop()
            self._observer.join()
            self._observer = None
            self._logger.info("Stopped watching plugin directory")