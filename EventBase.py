import asyncio

class EventLevel:
    INFO = 1
    WARNING = 2
    ERROR = 3
    CRITICAL = 4


class DeviceEvent:
    def __init__(self, name, level, text, data = None):
        self.name = name
        self.level = level
        self.text = text
        self.data = data

class EventSystem:
    def __init__(self):
        self.handlers = []
    def Subscribe(self, handler):
        self.handlers.append(handler)
    def Invoke(self, event):
        if not event : return
        for handler in self.handlers:
            handle = handler(event)
            asyncio.create_task(handle)