import asyncio
import EventBase
class Engine:
    def __init__(self, bus, devices, config, ctx):
        self.devices = devices
        self.config = config
        self.bus = bus
        self.ctx = ctx

    async def run(self):
        while not self.ctx.stopFlag.is_set():
            if not self.ctx.sleepFlag.is_set():
                tasks = [t.CheckState() for t in self.devices]
                eventsList = await asyncio.gather(*tasks)
                for events in eventsList:
                    for event in events:
                        self.bus.Invoke(event)
                text = ""
                text = text.join([t.GetFormatedInfo() for t in self.devices])
                
                self.bus.Invoke(EventBase.DeviceEvent("System", EventBase.EventLevel.INFO, text))
            await asyncio.sleep(self.config["check_interval"])
