"""BLE 设备扫描对话框。"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QListWidget, QListWidgetItem, QPushButton, QFrame, QMessageBox,
)

from ble.scanner import Scanner


class ScanDialog(QDialog):
    """扫描并选择 BLE 心率设备。"""
    device_selected = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("扫描 BLE 设备")
        self.setFixedSize(420, 400)

        v = QVBoxLayout(self)
        v.setContentsMargins(16, 12, 16, 12)
        v.setSpacing(8)

        t = QLabel("\U0001f50d  正在扫描 BLE 心率设备...")
        t.setStyleSheet("font-size: 14px; font-weight: bold; color: #eee;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(t)

        # 提示
        box = QFrame()
        box.setStyleSheet(
            "background: rgba(255,180,0,25); border: 1px solid rgba(255,180,0,80); "
            "border-radius: 8px;"
        )
        bl = QVBoxLayout(box)
        bl.setContentsMargins(10, 8, 10, 8)
        bt = QLabel("\U0001f4a1 提示")
        bt.setStyleSheet("color: #ffb800; font-weight: bold; font-size: 13px;")
        bl.addWidget(bt)
        bd = QLabel(
            "BLE 扫描仅支持标准蓝牙心率设备\n"
            "(如 Polar H10、小米手环等)\n\n"
            "Apple Watch 用户请使用「HTTP 接收」模式\n"
            "点击主界面的 iPhone 按钮查看设置教程"
        )
        bd.setStyleSheet("color: #ddc; font-size: 12px;")
        bd.setWordWrap(True)
        bl.addWidget(bd)
        v.addWidget(box)

        self._list = QListWidget()
        v.addWidget(self._list, 1)
        self._list.itemDoubleClicked.connect(self._on_select)

        hint = QLabel("双击设备连接 · 扫描持续 15 秒")
        hint.setStyleSheet("color: #888; font-size: 11px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(hint)

        br = QHBoxLayout()
        rescan = QPushButton("\U0001f504 重新扫描")
        rescan.setStyleSheet("background: #252540; color: #aaa;")
        rescan.clicked.connect(self._start_scan)
        br.addWidget(rescan)
        cancel = QPushButton("取消")
        cancel.setStyleSheet("background: #333; color: #aaa;")
        cancel.clicked.connect(self.reject)
        br.addWidget(cancel)
        v.addLayout(br)

        self._start_scan()

    def _start_scan(self):
        self._list.clear()
        self._scanner = Scanner()
        self._scanner.found.connect(self._on_found)
        self._scanner.done.connect(self._on_done)
        self._scanner.err.connect(self._on_err)
        self._scanner.start()

    def _on_found(self, dev):
        name = dev.name or "未知设备"
        rssi = getattr(dev, "rssi", "?")
        item = QListWidgetItem(f"{name}  (RSSI: {rssi})")
        item.setData(Qt.ItemDataRole.UserRole, dev)
        self._list.addItem(item)

    def _on_done(self):
        if self._list.count() == 0:
            QMessageBox.information(
                self, "扫描完成",
                "未发现 BLE 心率设备。\n\n"
                "请确认：\n"
                "  1. 心率设备已开启并处于广播模式\n"
                "  2. Windows 蓝牙已开启\n"
                "  3. 设备距电脑 < 5 米\n\n"
                "Apple Watch 用户请使用「HTTP 接收」模式。",
            )

    def _on_err(self, msg):
        QMessageBox.warning(self, "扫描错误", msg)

    def _on_select(self, item):
        dev = item.data(Qt.ItemDataRole.UserRole)
        if dev:
            self.device_selected.emit(dev)
            self.accept()
