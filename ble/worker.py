"""BLE 连接 Worker — 负责连接、数据接收、自动重连。"""

import asyncio
import struct
from dataclasses import dataclass
from typing import Optional

from PyQt6.QtCore import QThread, pyqtSignal

import bleak

from config import (
    HR_CHAR, CONNECT_TIMEOUT, CONNECT_RETRIES,
    RECONNECT_MAX, RECONNECT_BASE, RECONNECT_MAX_DELAY,
)
from .scanner import _is_apple_watch


@dataclass
class SensorStatus:
    """传感器接触状态。"""
    contact: Optional[bool] = None
    label: str = "未知"


class BLEWorker(QThread):
    """BLE 心率数据接收线程，包含自动重连逻辑。"""

    hr_update = pyqtSignal(int, object)    # (bpm, SensorStatus)
    status = pyqtSignal(str)
    reconnecting = pyqtSignal(int)
    disconnected = pyqtSignal(str)
    error = pyqtSignal(str)

    def __init__(self, device):
        super().__init__()
        self.device = device
        self._loop = None
        self._client: Optional[bleak.BleakClient] = None
        self._quit = False
        self.sensor = SensorStatus()
        self._is_apple = _is_apple_watch(device)

    def request_disconnect(self):
        self._quit = True
        if self._loop and self._loop.is_running():
            self._loop.call_soon_threadsafe(self._loop.stop)

    def run(self):
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._main())
        except Exception as e:
            self.error.emit(f"运行异常: {e}")
        finally:
            self._loop.close()

    async def _main(self):
        attempt = 0
        while not self._quit:
            attempt += 1
            self.status.emit("正在连接...")
            ok = False

            # 带重试的连接
            for r in range(CONNECT_RETRIES):
                if self._quit:
                    return
                try:
                    self._client = bleak.BleakClient(
                        self.device,
                        disconnected_callback=self._on_disconnect,
                    )
                    await self._client.connect(timeout=CONNECT_TIMEOUT)
                    ok = True
                    break
                except bleak.exc.BleakError as exc:
                    msg = str(exc).lower()
                    if any(c in msg for c in ("133", "137", "timeout")):
                        if r < CONNECT_RETRIES - 1:
                            self.status.emit(f"重试 ({r + 1}/{CONNECT_RETRIES})...")
                            await asyncio.sleep(2.0)
                        continue
                    raise
                except Exception:
                    if r < CONNECT_RETRIES - 1:
                        await asyncio.sleep(2.0)
                        continue
                    raise

            if self._quit:
                return

            if not ok:
                self.error.emit("BLE 连接失败")
                if attempt > RECONNECT_MAX:
                    self.disconnected.emit("重连失败次数过多，已停止。")
                    return
                delay = min(RECONNECT_BASE * 2 ** (attempt - 1), RECONNECT_MAX_DELAY)
                self.reconnecting.emit(attempt)
                self.status.emit(f"等待重连 ({int(delay)}s)...")
                await asyncio.sleep(delay)
                continue

            # 连接成功，订阅心率通知
            try:
                self.status.emit("已连接，验证服务...")
                await asyncio.sleep(1.0)
                await self._client.start_notify(HR_CHAR, self._on_hr)
                self.status.emit("监测中")
                attempt = 0
                while self._client.is_connected and not self._quit:
                    await asyncio.sleep(0.5)
            except asyncio.CancelledError:
                break
            except bleak.exc.BleakError as exc:
                if not self._quit:
                    self.error.emit(f"BLE 错误: {exc}")
            except Exception as exc:
                if not self._quit:
                    self.error.emit(f"异常: {exc}")

            await self._safe_disconnect()
            if self._quit:
                return
            if attempt > RECONNECT_MAX:
                self.disconnected.emit("重连失败次数过多，已停止。")
                return
            delay = min(RECONNECT_BASE * 2 ** (attempt - 1), RECONNECT_MAX_DELAY)
            self.reconnecting.emit(attempt)
            self.status.emit(f"等待重连 ({int(delay)}s)...")
            await asyncio.sleep(delay)

        self.status.emit("已断开")

    async def _safe_disconnect(self):
        if self._client and self._client.is_connected:
            try:
                await self._client.disconnect()
            except Exception:
                pass
        self._client = None

    def _on_disconnect(self, client):
        if not self._quit:
            self.status.emit("连接断开，准备重连...")

    def _on_hr(self, sender, data):
        """解析 BLE 心率通知数据包 (GATT 0x2A37)。"""
        if len(data) < 2:
            return
        flags = data[0]
        is16 = bool(flags & 0x01)
        has_contact = bool(flags & 0x02)
        contact = bool(flags & 0x04)

        if has_contact:
            self.sensor.contact = contact
            self.sensor.label = "佩戴中" if contact else "未佩戴"
        else:
            self.sensor.contact = None
            self.sensor.label = "已连接"

        if is16:
            hr = struct.unpack_from("<H", data, 1)[0] if len(data) >= 3 else 0
        else:
            hr = data[1]

        self.hr_update.emit(hr, self.sensor)
