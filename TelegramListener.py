import aiohttp
import asyncio
import Logger
import DeviceMediator
import TokenContext
class TelegramListener:
    def __init__(self, config, context):
        self.token = config["telegram_token"]
        self.IDs = config["telegram_IDs"]
        self.ctx = context

    async def CommandListener(self, service):
        url = f"https://api.telegram.org/bot{self.token}/getUpdates"
        offset = 0

        async with aiohttp.ClientSession() as session:
            while True:
                try:
                    params = {"offset": offset, "timeout": 30}

                    async with session.get(url, params=params) as answer:
                        if answer.status != 200:
                            await asyncio.sleep(5)
                            continue

                        data = await answer.json()

                        if not data["ok"] or not data["result"]:
                            continue

                        for update in data["result"]:
                            offset = update["update_id"] + 1

                            if "message" not in update:
                                continue
                            message = update["message"]
                            chatID = message["chat"]["id"]
                            text = message.get("text", "")

                            if chatID not in self.IDs:
                                continue
                            if text == "/log":
                                Logger.logger.info(f"Запрос логов от {chatID}")
                                await self.sendFile(chatID)
                            elif text == "/toner":
                                Logger.logger.info(f"Запрос состояния принтеров от {chatID}")
                                msg = ""
                                for div in service.GetReports():
                                    if div.type == "Printer":
                                        msg += div.details
                                await self.sendMessage(chatID, msg)
                            elif text == "/restart":
                                self.ctx.SetRestartFlag()
                            elif text == "/sleep":
                                await self.sendMessage(chatID, "Программа заснула")
                                self.ctx.Stop()
                            elif text == "/wakeup":
                                await self.sendMessage(chatID, "Программа проснулась")
                                self.ctx.Resume()
                            elif text == "/EXIT":
                                await self.sendMessage(chatID, "Программа умирает")
                                params = {"offset" : offset, "timeout" : 1}
                                try:
                                    async with await session.get(url, params=params) as answer:
                                        if answer.status == 200:
                                            await self.sendMessage(chatID, "Программа умерла")
                                            exit(0)
                                        else:
                                            await self.sendMessage(chatID, "Программа не упадёт, Telegram не подтвердил данное сообщение")
                                except Exception as e:
                                    await self.sendMessage(chatID, f"Программа не упадёт из-за ошибки {e}")

                            #elif text == "/update":
                                #await BotUpdater.UpdateConfig()
                                #await sendMessage(token, chatID, "Обновление успешно?")


                except Exception as e:
                    Logger.logger.error(f"Ошибка: {e}")
                    await asyncio.sleep(5)

    async def sendFile(self, chatID):
        url = f"https://api.telegram.org/bot{self.token}/sendDocument"
        try:
            with open("bot.log", "rb") as f:
                data = aiohttp.FormData()
                data.add_field('chat_id', str(chatID))
                data.add_field('document', f, filename='bot_logs.txt')

                async with aiohttp.ClientSession() as session:
                    async with session.post(url, data=data) as answer:
                        if answer.status == 200:
                            Logger.logger.info("Логи успешно отправились")
                        else:
                            await self.sendMessage(chatID, f"Логи не были отправлены, статус: {answer.status}")
                            Logger.logger.error(f"Логи не были отправлены: {answer.status}")
        except Exception as e:
            Logger.logger.error(f"Ошибка отправки при исключении: {e}")

    async def sendMessage(self, chatID, msg):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"

        data = {
            "chat_id": chatID,
            "text": msg,
            "parse_mode": "HTML"
        }
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data) as answer:
                    if answer.status == 200:
                        Logger.logger.info(f"Отправка {chatID} успешна")
                    else:
                        Logger.logger.error(f"Ошибка отправки при {answer.status}")
        except Exception as e:
            Logger.logger.error(f"Ошибка отправки при исключении: {e}")


    
