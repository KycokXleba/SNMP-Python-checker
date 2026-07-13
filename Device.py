from SNMPGetter import GetOIDInfo
import TelegramSendAlert
import asyncio
import EventBase
import DeviceMediator
import Logger

class Device:
    def __init__(self, name, IP):
        self.name = name
        self.ip = IP
    async def CheckState(self):
        raise NotImplemented
    def GetSnapShot(self) -> dict:
        raise NotImplemented
    def GetDTO(self):
        raise NotImplemented

class Printer(Device):
    def __init__(self, name, IP, Cartridges, config):
        '''
        Cartridges = 
        {
            "color":
            {
                "current": "OIDNow"
                "max": "OIDMax"
                "warning": "10"
            }
        }

        '''
        super().__init__(name, IP)
        self.config = config
        self.Cartridges = Cartridges
        for color, item in self.Cartridges.items():
            item["status"] = 0
            item["isWarning"] = False

        self.isError = False
        self.LastError = None
        self.TextOnWarning = self.config["telegram_massage"]

            

    async def CheckState(self):

        try:
            error, bind = await GetOIDInfo(self.ip, "1.3.6.1.2.1.1.5.0", True, self.config)
            if not self.isError and any(error):
                self.isError = True
                return [EventBase.DeviceEvent(self.name, EventBase.EventLevel.ERROR, f"Принтер {self.name}({self.ip}) шлёт ошибку: {error}")]
                
            elif self.isError and not any(error):
                self.isError = False
            if self.isError : return []
            
        except Exception as e:
            Logger.logger.error(f"Не удалось проверить состояние принтера, ошибки: {e}")
            return [EventBase.DeviceEvent(self.name, EventBase.EventLevel.ERROR, e)]

        tasks = []

        cartKeys = list(self.Cartridges.keys())

        for color in cartKeys:
            cart = self.Cartridges[color]
            tasks.append(self.CheckCartridge(cart))
            
        await asyncio.gather(*tasks)
        events = []
        for color, cart in self.Cartridges.items():
            prcnt = cart["status"]
            warningLevel = float(cart["warning"])

            if prcnt <= warningLevel and not cart["isWarning"]:
                cart["isWarning"] = True
                msg = self.TextOnWarning.replace("{NAME}", f"{self.name}").replace("{COLOR}", cart["color"]).replace("{IP}", f"{self.ip}").replace("{PRCNT}", f"{prcnt:.2f}")
                events.append(EventBase.DeviceEvent(self.name, EventBase.EventLevel.WARNING, msg))
            elif prcnt > warningLevel and cart["isWarning"]:
                cart["isWarning"] = False
                events.append(EventBase.DeviceEvent(self.name, EventBase.EventLevel.INFO, f"Картридж \"{color}\" заменён у принтера {self.name}({self.ip})"))

        return events

    async def CheckCartridge(self, cart):
        try:
            resultNow, resultMax = await asyncio.gather(GetOIDInfo(self.ip, cart["current"], False, self.config), GetOIDInfo(self.ip, cart["max"], False, self.config))
            resultNow = float(resultNow)
            resultMax = float(resultMax)

            if resultMax == 0: return

            prcnt = (resultNow) / (resultMax) * 100

            cart["status"] = prcnt

            #warningLevel = int(cart["warning"])

            '''
            if (prcnt <= warningLevel and not cart["isWarning"]):

                cart["isWarning"] = True

                #massage = GlobalInfo.Info.massage
                #massage = massage.replace("{NAME}", f"{self.name}").replace("{COLOR}", cart["color"]).replace("{IP}", f"{self.ip}").replace("{PRCNT}", f"{prcnt:.2f}")

                #await TelegramSendAlert.SendMassage(GlobalInfo.Info.tgToken, GlobalInfo.Info.tgIDs, massage)
                return EventBase.DeviceEvent(self.name, EventBase.EventLevel.WARNING, self.TextOnWarning.replace("{NAME}", f"{self.name}").replace("{COLOR}", cart["color"]).replace("{IP}", f"{self.ip}").replace("{PRCNT}", f"{prcnt:.2f}"))

            elif (prcnt > int(cart["warning"]) and cart["isWarning"]):

                cart["isWarning"] = False

            text = "=" * 10 + f"Принтер {self.name} ({self.ip}) \n" + "=" * 10

            for color, cartridge in self.Cartridges.items():
                text += f"{color} |{cartridge['color']}| / V: {cartridge['status']} / W: {cartridge['warning']} \n" + "-" * 10
            return EventBase.DeviceEvent(self.name, EventBase.EventLevel.INFO, text)
            '''
        except Exception as e:
            Logger.logger.error(("ОШИБКА РАСЧЁТА У " + cart["color"], f"в принтере {self.name} под адрессом {self.ip} | " f"{e}, возможно нет соеденения с устройством или неверный OID"))            

    def GetSnapShot(self) -> dict:
        snap = {}
        snap["IP"] = self.ip
        snap["Name"] = self.name
        carts = {}
        for color in list(self.Cartridges.keys()):
            cart = {}
            cart["Color"] = self.Cartridges[color]["color"]
            cart["Value"] = self.Cartridges[color]["status"]
            cart["Treshold"] = self.Cartridges[color]["warning"]
            carts[color] = cart

        snap["Carts"] = carts
        return snap
            #Logger.logger.info((cart["color"] + ":", f"{cart['status']:.2f}",  " | ", int(cart["warning"])))
        #Logger.logger.info("-"*30)
    def GetFormatedInfo(self):
        snap = self.GetSnapShot()
        info = "=" * 10 + f"<b>{snap['Name']}</b> ({snap['IP']})" + "=" * 10 + "\n"
        for color, cart in snap["Carts"].items():
            info += f"{cart['Color']} : {cart['Value']:.2f} | {cart['Treshold']} \n"
        return info


    def GetDTO(self):
        return DeviceMediator.DeviceStatus(self.name, self.ip, "Printer", self.GetFormatedInfo())