import os
import sys
import signal

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.api.app import create_app
from backend.core.config import Config

def signal_handler(signal, frame):
    print("Shutting down gracefully...")
    plugin_manager.stop_watching()
    sys.exit(0)

if __name__ == '__main__':
    app, plugin_manager = create_app()
    
    config = Config()
    host = config.get('server.host', '0.0.0.0')
    port = config.get('server.port', 5000)
    debug = config.get('server.debug', True)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    plugin_manager.scan_plugins()
    plugin_manager.start_watching()
    
    app.run(host=host, port=port, debug=debug, use_reloader=False)