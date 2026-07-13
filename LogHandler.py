import Logger
import EventBase

class SystemLogHandler:
    async def HandleEvent(self, event):
        if event.level == EventBase.EventLevel.INFO and event.name == "System":
            Logger.logger.info(event.text)
            
        elif event.level == EventBase.EventLevel.ERROR:
            Logger.logger.error(f"[{event.name}] {event.text}")