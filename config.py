"""全局配置常量。"""

import re
from PyQt6.QtGui import QColor

# ── BLE UUID ──
HR_SVC = "0000180d-0000-1000-8000-00805f9b34fb"
HR_CHAR = "00002a37-0000-1000-8000-00805f9b34fb"

# ── Apple Watch 名称匹配 ──
APPLE_NAMES = [re.compile(r"apple\s*watch", re.I), re.compile(r"aw[\s\-_]?\d", re.I)]

# ── BLE 连接参数 ──
SCAN_TIMEOUT = 15.0
CONNECT_TIMEOUT = 20.0
CONNECT_RETRIES = 3
RECONNECT_MAX = 10
RECONNECT_BASE = 1.0
RECONNECT_MAX_DELAY = 30.0

# ── HTTP 服务器 ──
HTTP_PORT = 8888

# ── UI 参数 ──
WIN_W, WIN_H = 480, 620
DEFAULT_FONT = 48
MIN_FONT, MAX_FONT = 24, 80
DEFAULT_BG = QColor(15, 15, 30, 230)

# ── 心率区间 ──
# (上限, 名称, 颜色)
HR_ZONES = [
    (100, "热身", QColor(100, 200, 255)),
    (120, "燃脂", QColor(80, 220, 120)),
    (140, "有氧", QColor(255, 220, 50)),
    (160, "无氧", QColor(255, 140, 50)),
    (999, "极限", QColor(255, 50, 50)),
]

# ── 历史数据 ──
HISTORY_MAX = 300  # 最多保留 300 个数据点（约 5 分钟 @1s 间隔）

# ── 样式 ──
STYLESHEET = """
QMainWindow { background: #0f0f1e; }
QDialog {
    background: #1a1a2e; color: #eee;
    border: 1px solid #333; border-radius: 10px;
}
QLabel { color: #ddd; }
QPushButton {
    border: none; border-radius: 6px; padding: 8px 16px;
    font-size: 13px; font-weight: bold;
}
QComboBox {
    background: #252540; color: #eee; border: 1px solid #444;
    border-radius: 5px; padding: 5px 12px; font-size: 13px;
}
QComboBox QAbstractItemView {
    background: #252540; color: #eee;
    selection-background-color: #4a6cf7;
}
QSlider::groove:horizontal {
    height: 6px; background: #333; border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #4a6cf7; width: 18px; height: 18px;
    margin: -6px 0; border-radius: 9px;
}
QSlider::sub-page:horizontal { background: #4a6cf7; border-radius: 3px; }
QSpinBox {
    background: #252540; color: #eee; border: 1px solid #444;
    border-radius: 4px; padding: 4px; font-size: 13px;
}
QListWidget {
    background: #16162a; color: #eee; border: 1px solid #333;
    border-radius: 6px; font-size: 13px; padding: 4px;
}
QListWidget::item { padding: 6px 8px; border-radius: 4px; }
QListWidget::item:selected { background: #4a6cf7; }
QListWidget::item:hover { background: #252540; }
QTextEdit {
    background: #16162a; color: #aaffaa; border: 1px solid #333;
    border-radius: 6px; font-family: Consolas, monospace; font-size: 12px;
    padding: 8px;
}
QToolTip {
    background: #252540; color: #eee; border: 1px solid #4a6cf7;
    border-radius: 4px; padding: 4px 8px;
}
"""
