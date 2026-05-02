from flask import Blueprint, jsonify, request
from backend.core.plugin_manager import PluginManager
from backend.core.logging import Logger
from backend.core.config import Config

plugin_bp = Blueprint('plugins', __name__)

def init_routes(app, plugin_manager: PluginManager):
    @plugin_bp.route('/api/plugins', methods=['GET'])
    def get_plugins():
        plugins = plugin_manager.get_all_plugins_info()
        return jsonify({'plugins': plugins})

    @plugin_bp.route('/api/plugins/<name>', methods=['GET'])
    def get_plugin(name):
        plugin = plugin_manager.get_plugin_info(name)
        if plugin is None:
            return jsonify({'error': 'Plugin not found'}), 404
        return jsonify(plugin)

    @plugin_bp.route('/api/plugins/<name>/load', methods=['POST'])
    def load_plugin(name):
        success = plugin_manager.load_plugin(name)
        if success:
            return jsonify({'status': 'success', 'message': f'Plugin {name} loaded'})
        return jsonify({'status': 'error', 'message': f'Failed to load plugin {name}'}), 500

    @plugin_bp.route('/api/plugins/<name>/unload', methods=['POST'])
    def unload_plugin(name):
        success = plugin_manager.unload_plugin(name)
        if success:
            return jsonify({'status': 'success', 'message': f'Plugin {name} unloaded'})
        return jsonify({'status': 'error', 'message': f'Failed to unload plugin {name}'}), 500

    @plugin_bp.route('/api/plugins/<name>/start', methods=['POST'])
    def start_plugin(name):
        success = plugin_manager.start_plugin(name)
        if success:
            return jsonify({'status': 'success', 'message': f'Plugin {name} started'})
        return jsonify({'status': 'error', 'message': f'Failed to start plugin {name}'}), 500

    @plugin_bp.route('/api/plugins/<name>/stop', methods=['POST'])
    def stop_plugin(name):
        success = plugin_manager.stop_plugin(name)
        if success:
            return jsonify({'status': 'success', 'message': f'Plugin {name} stopped'})
        return jsonify({'status': 'error', 'message': f'Failed to stop plugin {name}'}), 500

    @plugin_bp.route('/api/plugins/<name>/reload', methods=['POST'])
    def reload_plugin(name):
        success = plugin_manager.hot_reload_plugin(name)
        if success:
            return jsonify({'status': 'success', 'message': f'Plugin {name} reloaded'})
        return jsonify({'status': 'error', 'message': f'Failed to reload plugin {name}'}), 500

    @plugin_bp.route('/api/plugins/scan', methods=['POST'])
    def scan_plugins():
        found = plugin_manager.scan_plugins()
        return jsonify({'status': 'success', 'found': found})

    @plugin_bp.route('/api/logs', methods=['GET'])
    def get_logs():
        config = Config()
        log_file = config.get('logging.file', 'logs/app.log')
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                max_lines = int(request.args.get('max_lines', 100))
                logs = ''.join(lines[-max_lines:])
            return jsonify({'logs': logs})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @plugin_bp.route('/api/logs/clear', methods=['POST'])
    def clear_logs():
        Logger.clear_logs()
        return jsonify({'status': 'success', 'message': 'Logs cleared'})

    app.register_blueprint(plugin_bp)