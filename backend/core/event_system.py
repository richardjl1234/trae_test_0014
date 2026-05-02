class EventSystem:
    def __init__(self, max_listeners=100):
        self._listeners = {}
        self._max_listeners = max_listeners

    def on(self, event_name, callback):
        if event_name not in self._listeners:
            self._listeners[event_name] = []
        if len(self._listeners[event_name]) >= self._max_listeners:
            raise ValueError(f"Max listeners ({self._max_listeners}) exceeded for event '{event_name}'")
        self._listeners[event_name].append(callback)

    def off(self, event_name, callback):
        if event_name in self._listeners:
            self._listeners[event_name].remove(callback)

    def emit(self, event_name, *args, **kwargs):
        if event_name in self._listeners:
            for callback in list(self._listeners[event_name]):
                try:
                    callback(*args, **kwargs)
                except Exception as e:
                    print(f"Error in event handler for '{event_name}': {e}")

    def once(self, event_name, callback):
        def wrapper(*args, **kwargs):
            callback(*args, **kwargs)
            self.off(event_name, wrapper)
        self.on(event_name, wrapper)

    def get_listeners(self, event_name):
        return self._listeners.get(event_name, [])

    def remove_all_listeners(self, event_name=None):
        if event_name is None:
            self._listeners = {}
        elif event_name in self._listeners:
            del self._listeners[event_name]