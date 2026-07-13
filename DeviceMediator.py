class DeviceStatus:
    def __init__(self, name, ip, type, details):
        self.name = name
        self.ip = ip
        self.type = type
        self.details = details

class DeviceMediator:
    def __init__(self, devices):
        self.devices = devices
    def GetReports(self):
        report = []
        for div in self.devices:
            report.append(div.GetDTO())
        return report