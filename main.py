"""
BLE 心率监测桌面应用 v5.0 — 模块化双模式版
============================================
支持两种心率数据源：
  模式 1: BLE 直连 — 扫描标准蓝牙心率设备（心率带、手环等）
  模式 2: HTTP 接收 — iPhone 快捷指令读取 Apple Watch 心率，通过局域网发送到本软件

  ┌─────────────┐  HealthKit   ┌──────────┐  HTTP/WiFi  ┌──────────┐
  │ Apple Watch  │ ──────────→ │  iPhone  │ ──────────→ │ 本软件   │
  │ (心率传感器) │             │ 快捷指令  │  :8888     │ PC 桌面端 │
  └─────────────┘             └──────────┘             └──────────┘

  ┌─────────────┐    BLE       ┌──────────┐
  │ 心率带/手环  │ ──────────→ │ 本软件   │  (Polar H10, 小米手环等)
  │ (0x180D)    │             │ PC 桌面端 │
  └─────────────┘             └──────────┘

依赖安装：pip install PyQt6 bleak pyqtgraph
"""

import sys
import socket
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QColor, QFont, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QSystemTrayIcon,
    QMenu, QFileDialog, QMessageBox, QFrame,
)

from config import (
    DEFAULT_BG, HTTP_PORT, STYLESHEET, WIN_W, WIN_H,
    DEFAULT_FONT, HR_ZONES,
)
from http.server import HRHTTPServer
from http.bridge import HRDataBridge
from ble.worker import BLEWorker
from data.history import HRHistory
from data.export import export_csv
from gui.hr_display import HRDisplay
from gui.hr_chart import HRChart
from gui.scan_dialog import ScanDialog
from gui.settings_panel import SettingsPanel
from gui.iphone_dialog import iPhoneSetupDialog


def get_local_ip() -> str:
    """获取本机局域网 IP 地址。"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class MainWindow(QMainWindow):
    """主窗口。"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("BLE 心率监测")
        self.resize(WIN_W, WIN_H)
        self.setMinimumSize(320, 300)

        self._worker: Optional[BLEWorker] = None
        self._bg = DEFAULT_BG
        self._settings_visible = False
        self._history = HRHistory()

        central = QWidget()
        self.setCentralWidget(central)
        self._layout = QVBoxLayout(central)
        self._layout.setContentsMargins(10, 10, 10, 10)
        self._layout.setSpacing(8)

        # ── 顶栏 ──
        top = QHBoxLayout()
        title = QLabel("❤  心率监测")
        title.setStyleSheet(
            "color: #eee; font-size: 16px; font-weight: bold; background: transparent;"
        )
        top.addWidget(title)
        top.addStretch()

        self._ble_btn = QPushButton("\U0001f4e1 BLE 扫描")
        self._ble_btn.setStyleSheet(
            "QPushButton { background: #4a6cf7; color: white; padding: 7px 14px; }"
            "QPushButton:hover { background: #3a5ce5; }"
        )
        self._ble_btn.clicked.connect(self._start_scan)
        top.addWidget(self._ble_btn)

        self._iphone_btn = QPushButton("\U0001f4f1 iPhone")
        self._iphone_btn.setStyleSheet(
            "QPushButton { background: #ff9800; color: white; padding: 7px 14px; }"
            "QPushButton:hover { background: #e68a00; }"
        )
        self._iphone_btn.clicked.connect(self._show_iphone_guide)
        top.addWidget(self._iphone_btn)

        self._settings_btn = QPushButton("⚙")
        self._settings_btn.setStyleSheet(
            "QPushButton { background: #333; color: #ddd; padding: 7px 12px; }"
            "QPushButton:hover { background: #444; }"
        )
        self._settings_btn.clicked.connect(self._toggle_settings)
        top.addWidget(self._settings_btn)
        self._layout.addLayout(top)

        # ── 心率显示 ──
        self._display = HRDisplay()
        self._display.clicked.connect(self._toggle_settings)
        self._layout.addWidget(self._display)

        # ── 统计栏 ──
        self._stats = QLabel("平均: --  最高: --  最低: --")
        self._stats.setStyleSheet(
            "color: #888; font-size: 11px; background: transparent; padding: 2px;"
        )
        self._layout.addWidget(self._stats)

        # ── 心率曲线 ──
        self._chart = HRChart()
        self._layout.addWidget(self._chart, 1)

        # ── 设置面板 ──
        self._settings = SettingsPanel()
        self._settings.hide()
        self._settings.disconnect_clicked.connect(self._disconnect)
        self._settings.rescan_clicked.connect(self._start_scan)
        self._settings.font_changed.connect(self._display.set_font_size)
        self._settings.color_changed.connect(self._apply_bg)
        self._settings.reset_clicked.connect(self._reset)
        self._settings.closed.connect(self._toggle_settings)
        self._settings.export_clicked.connect(self._do_export)
        self._layout.addWidget(self._settings)

        # ── 底栏 ──
        self._status_bar = QLabel("就绪")
        self._status_bar.setStyleSheet(
            "color: #888; font-size: 11px; background: transparent; padding: 4px;"
        )
        self._layout.addWidget(self._status_bar)

        # ── HTTP 服务器 ──
        self._bridge = HRDataBridge()
        self._bridge.hr_received.connect(self._on_http_hr)
        self._http = HRHTTPServer(self._bridge)
        try:
            self._http.start()
            self._local_ip = get_local_ip()
            self._status_bar.setText(
                f"HTTP 服务已启动: {self._local_ip}:{HTTP_PORT} — 等待数据"
            )
        except Exception as e:
            self._local_ip = "127.0.0.1"
            self._status_bar.setText(f"HTTP 服务启动失败: {e}")

        # ── 系统托盘 ──
        self._setup_tray()
        self.setStyleSheet(STYLESHEET)

    # ─── 托盘 ───

    def _setup_tray(self):
        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self._make_icon())
        self._tray.setToolTip("BLE 心率监测")
        menu = QMenu()
        a1 = QAction("显示窗口", self)
        a1.triggered.connect(self._show)
        menu.addAction(a1)
        a2 = QAction("BLE 扫描", self)
        a2.triggered.connect(self._start_scan)
        menu.addAction(a2)
        a3 = QAction("iPhone 设置教程", self)
        a3.triggered.connect(self._show_iphone_guide)
        menu.addAction(a3)
        menu.addSeparator()
        a4 = QAction("退出", self)
        a4.triggered.connect(self._quit)
        menu.addAction(a4)
        self._tray.setContextMenu(menu)
        self._tray.activated.connect(
            lambda r: self._show()
            if r == QSystemTrayIcon.ActivationReason.DoubleClick else None
        )
        self._tray.show()

    def _make_icon(self):
        from PyQt6.QtGui import QPainter
        px = QPixmap(64, 64)
        px.fill(QColor(74, 108, 247))
        p = QPainter(px)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QColor(255, 255, 255))
        p.setFont(QFont("Segoe UI Emoji", 36))
        p.drawText(px.rect(), Qt.AlignmentFlag.AlignCenter, "♥")
        p.end()
        return QIcon(px)

    def _show(self):
        self.showNormal()
        self.activateWindow()

    def _quit(self):
        if self._worker:
            self._worker.request_disconnect()
            self._worker.wait(2000)
        self._http.stop()
        self._tray.hide()
        QApplication.instance().quit()

    # ─── BLE 扫描 ───

    def _start_scan(self):
        dlg = ScanDialog(self)
        dlg.device_selected.connect(self._connect_ble)
        dlg.exec()

    # ─── BLE 连接 ───

    def _connect_ble(self, dev):
        if self._worker:
            self._worker.request_disconnect()
            self._worker.wait(1500)

        self._worker = BLEWorker(dev)
        self._worker.hr_update.connect(self._on_ble_hr)
        self._worker.status.connect(self._on_ble_status)
        self._worker.reconnecting.connect(
            lambda n: self._notify(f"第 {n} 次重连...")
        )
        self._worker.disconnected.connect(self._on_ble_disconnect)
        self._worker.error.connect(self._on_ble_error)
        self._worker.start()

        self._display.set_status(f"BLE: {dev.name or dev.address}")
        self._display.set_source(f"BLE — {dev.name or dev.address}")
        self._status_bar.setText(f"BLE 连接中: {dev.name or dev.address}")

    def _disconnect(self):
        if self._worker:
            self._worker.request_disconnect()
            self._notify("已断开 BLE")
            self._display.set_status("已断开")
            self._display.set_source("")
            self._display.set_bpm(0)

    # ─── BLE 回调 ───

    def _on_ble_hr(self, bpm, sensor):
        self._record_hr(bpm)
        self._display.set_contact(sensor.label)

    def _on_ble_status(self, s):
        self._display.set_status(s)

    def _on_ble_disconnect(self, msg):
        self._notify(msg)
        self._display.set_status("已断开")
        self._display.set_bpm(0)

    def _on_ble_error(self, msg):
        self._display.set_status("BLE 错误")

    # ─── HTTP 心率接收 ───

    def _on_http_hr(self, bpm: int, source: str):
        self._record_hr(bpm, source=f"HTTP — {source}")
        self._display.set_status("HTTP 连接中")
        self._display.set_contact("已连接")

    # ─── 通用心率记录 ───

    def _record_hr(self, bpm: int, source: str = ""):
        self._display.set_bpm(bpm)
        if source:
            self._display.set_source(source)
        self._history.append(bpm)
        self._chart.append(bpm)
        self._update_stats()

    def _update_stats(self):
        h = self._history
        if h.count == 0:
            return
        self._stats.setText(
            f"平均: {h.avg:.0f}  最高: {h.max_hr}  最低: {h.min_hr}  "
            f"| 数据点: {h.count}"
        )

    # ─── 数据导出 ───

    def _do_export(self):
        if self._history.count == 0:
            QMessageBox.information(self, "导出", "暂无心率数据可导出。")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "导出心率数据", "heartrate_export.csv", "CSV 文件 (*.csv)"
        )
        if path:
            n = export_csv(self._history.get_all(), path)
            QMessageBox.information(self, "导出成功", f"已导出 {n} 条数据到:\n{path}")

    # ─── iPhone 教程 ───

    def _show_iphone_guide(self):
        dlg = iPhoneSetupDialog(self._local_ip, HTTP_PORT, self)
        dlg.exec()

    # ─── 设置 ───

    def _toggle_settings(self):
        self._settings_visible = not self._settings_visible
        self._settings.setVisible(self._settings_visible)

    def _apply_bg(self, c):
        self._bg = c
        self._display.set_bg(c)

    def _reset(self):
        self._display.set_font_size(DEFAULT_FONT)
        self._bg = DEFAULT_BG
        self._display.set_bg(DEFAULT_BG)

    def _notify(self, msg):
        self._tray.showMessage(
            "BLE 心率监测", msg,
            QSystemTrayIcon.MessageIcon.Information, 3000,
        )

    def closeEvent(self, e):
        e.ignore()
        self.hide()
        self._tray.showMessage(
            "BLE 心率监测", "已最小化到托盘",
            QSystemTrayIcon.MessageIcon.Information, 1500,
        )


# ═══════════════════════════ 入口 ═══════════════════════════

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("BLE 心率监测")
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
