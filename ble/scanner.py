"""BLE 设备扫描器。"""

import asyncio
from PyQt6.QtCore import QThread, pyqtSignal
import bleak

from config import HR_SVC, APPLE_NAMES, SCAN_TIMEOUT


def _is_apple_watch(device) -> bool:
    name = device.name or ""
    return any(p.search(name) for p in APPLE_NAMES)


class Scanner(QThread):
    """后台 BLE 扫描，发现心率设备后发射信号。"""
    found = pyqtSignal(object)
    done = pyqtSignal()
    err = pyqtSignal(str)

    def __init__(self, timeout: float = SCAN_TIMEOUT):
        super().__init__()
        self.timeout = timeout
        self._stop = False

    def cancel(self):
        self._stop = True

    def run(self):
        try:
            asyncio.run(self._scan())
        except Exception as e:
            if not self._stop:
                self.err.emit(str(e))

    async def _scan(self):
        devices = await bleak.BleakScanner.discover(
            timeout=self.timeout, return_adv=True
        )
        if self._stop:
            return
        for dev, adv in devices.values():
            uuids = set(getattr(adv, "service_uuids", []))
            if not uuids:
                uuids = set(getattr(adv, "metadata", {}).get("uuids", []))
            if uuids & {HR_SVC} or _is_apple_watch(dev):
                self.found.emit(dev)
        self.done.emit()
