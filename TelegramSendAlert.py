import aiohttp
import asyncio
import Logger
class TelegramSender:
    def __init__(self, config):
        self.token = config["telegram_token"]
        self.IDs = config["telegram_IDs"]

    async def SendMassage(self, message):
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        
        data = {
            "chat_id": "",
            "text": message,
            "parse_mode": "HTML"
        }

        try:
            async with aiohttp.ClientSession() as session:
                for id in self.IDs:
                    data["chat_id"] = id
                    async with session.post(url, json=data) as answer:
                        if answer.status == 200:
                            Logger.logger.info(f"Сообщение отправлено: {id}")
                        else:
                            Logger.logger.error(f"Ошибка1: {answer.status}")
        except Exception as e:
            Logger.logger.error(f"Ошибка2: {e}")