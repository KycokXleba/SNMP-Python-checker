import TelegramListener
import TelegramSendAlert
import EventBase

class TelegramHandler:
    def __init__(self, config, mediator, ctx):

        self.listener = TelegramListener.TelegramListener(config, ctx)
        self.sender = TelegramSendAlert.TelegramSender(config)
        self.mediator = mediator

    async def StartListen(self):
        await self.listener.CommandListener(self.mediator)

    async def GetEvent(self, event):
        if event.level == EventBase.EventLevel.WARNING:
            await self.sender.SendMassage(event.text)
        elif event.level == EventBase.EventLevel.ERROR:
            await self.sender.SendMassage(event.text)