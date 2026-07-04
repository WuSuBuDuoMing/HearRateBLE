"""HTTP 服务器与 Qt 主线程之间的信号桥梁。"""

from PyQt6.QtCore import QObject, pyqtSignal


class HRDataBridge(QObject):
    """HTTP 数据 → Qt 主线程信号桥。"""
    hr_received = pyqtSignal(int, str)   # (bpm, 来源描述)
