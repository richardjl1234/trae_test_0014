import logging
import os
from datetime import datetime
from .config import Config

class Logger:
    _loggers = {}

    @staticmethod
    def get_logger(name: str):
        if name in Logger._loggers:
            return Logger._loggers[name]
        
        config = Config()
        log_level = config.get('logging.level', 'INFO')
        log_format = config.get('logging.format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        log_file = config.get('logging.file', 'logs/app.log')

        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, log_level))

        os.makedirs(os.path.dirname(log_file), exist_ok=True)

        formatter = logging.Formatter(log_format)

        file_handler = logging.FileHandler(log_file)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        Logger._loggers[name] = logger
        return logger

    @staticmethod
    def get_plugin_logger(plugin_name: str):
        return Logger.get_logger(f'plugin.{plugin_name}')

    @staticmethod
    def clear_logs():
        config = Config()
        log_file = config.get('logging.file', 'logs/app.log')
        if os.path.exists(log_file):
            with open(log_file, 'w'):
                pass