import os
import sys
from flask import Flask, send_from_directory
from flask_cors import CORS

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.core.config import Config
from backend.core.event_system import EventSystem
from backend.core.plugin_manager import PluginManager
from backend.api.routes import init_routes

def create_app():
    app = Flask(__name__, static_folder='../../frontend', static_url_path='')
    CORS(app)
    
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.yaml')
    config = Config(config_path)
    
    event_system = EventSystem(max_listeners=config.get('event.max_listeners', 100))
    plugin_manager = PluginManager(event_system)
    
    init_routes(app, plugin_manager)
    
    @app.route('/')
    def index():
        return send_from_directory('../../frontend', 'index.html')
    
    return app, plugin_manager