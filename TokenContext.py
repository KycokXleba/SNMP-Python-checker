import asyncio
class TokenContext:
    def __init__(self):
        self.stopFlag = asyncio.Event()
        self.sleepFlag = asyncio.Event()

    def SetRestartFlag(self):
        self.stopFlag.set()
    
    def Stop(self):
        self.sleepFlag.set()
        
    def Resume(self):
        self.sleepFlag.clear()