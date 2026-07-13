import Device
import asyncio 
import Logger
import ConfigReader
import TelegramHandler
import TelegramSendAlert
import EventBase
import Engine
import DeviceMediator
import time
import LogHandler
import TokenContext

async def Start(config):
    tgSendler = TelegramSendAlert.TelegramSender(config)
    ctx = TokenContext.TokenContext()
    printers = [Device.Printer(p["name"], p["ip"], p["cartridges"], config) for p in config["printers"]]
    bus = EventBase.EventSystem()
    mediator = DeviceMediator.DeviceMediator(printers)
    tgHandler = TelegramHandler.TelegramHandler(config, mediator, ctx)
    logHandler = LogHandler.SystemLogHandler()
    bus.Subscribe(tgHandler.GetEvent)
    bus.Subscribe(logHandler.HandleEvent)
    engine = Engine.Engine(bus, printers, config, ctx)
    tgTask = asyncio.create_task(tgHandler.StartListen())
    asyncio.create_task(tgSendler.SendMassage("Запуск программы успешен!"))
    await engine.run()
    tgTask.cancel()
        
if __name__ == "__main__":
    
    while True:
        try:
            config = ConfigReader.loadConfig()
            if not config:
                Logger.logger.critical("Не удалось загрузить конфигурацию. Остановка.")
                exit(1)
            asyncio.run(Start(config))
        except Exception as e:
            Logger.logger.error(f"Ошибка: {e}")
            msg = f"<b> Программа была завершена с ошибкой: </b> {e}"
            try:
                tgSendler = TelegramSendAlert.TelegramSender(config)
                asyncio.run(tgSendler.SendMassage(msg))
            except Exception as e:
                Logger.logger.error(f"Ну удалось отправить уведомление о падении: {e}")
            time.sleep(10)

