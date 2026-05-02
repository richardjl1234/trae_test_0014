import yaml
import os
from typing import Dict, Any

class Config:
    _instance = None

    def __new__(cls, config_path=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config = {}
            if config_path:
                cls._instance.load(config_path)
        return cls._instance

    def load(self, config_path: str):
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                self._config = yaml.safe_load(f)
        else:
            raise FileNotFoundError(f"Config file not found: {config_path}")

    def get(self, key: str, default=None) -> Any:
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any):
        keys = key.split('.')
        config = self._config
        for i, k in enumerate(keys[:-1]):
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def reload(self):
        self._config = {}
        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')
        self.load(config_path)

    @property
    def raw(self) -> Dict[str, Any]:
        return self._config