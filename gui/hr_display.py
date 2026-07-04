"""心率数字显示组件 — 带脉冲动画。"""

import math
from PyQt6.QtCore import Qt, QTimer, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QFont
from PyQt6.QtWidgets import QWidget

from config import DEFAULT_FONT, DEFAULT_BG, HR_ZONES


def _hr_color(bpm: int) -> QColor:
    """根据心率区间返回颜色。"""
    for limit, _name, color in HR_ZONES:
        if bpm <= limit:
            return color
    return QColor(255, 50, 50)


class HRDisplay(QWidget):
    """心率数字 + LIVE 标签 + 传感器状态 + 数据来源。"""
    clicked = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._bpm = 0
        self._fsz = DEFAULT_FONT
        self._bg = DEFAULT_BG
        self._pulse = 0.0
        self._anim = False
        self._status = "等待连接..."
        self._contact = "未知"
        self._source = ""
        self.setMinimumSize(200, 160)

        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)

    def set_bpm(self, v):
        if v != self._bpm:
            self._bpm = v
            self._pulse = 0.0
            self._anim = True
            if not self._timer.isActive():
                self._timer.start()
            self.update()

    def set_font_size(self, v):
        self._fsz = v
        self.update()

    def set_bg(self, c):
        self._bg = c
        self.update()

    def set_status(self, s):
        self._status = s
        self.update()

    def set_contact(self, c):
        self._contact = c
        self.update()

    def set_source(self, s):
        self._source = s
        self.update()

    def _tick(self):
        if self._anim:
            self._pulse += 0.04
            if self._pulse >= 1.0:
                self._pulse = 0.0
                self._anim = False
                self._timer.stop()
            self.update()

    def paintEvent(self, e):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect())

        # 背景
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(self._bg)
        p.drawRoundedRect(r.adjusted(2, 2, -2, -2), 16, 16)

        # 心率数字
        sc = 1.0
        if self._anim:
            t = self._pulse
            sc = 1.0 + 0.12 * math.sin(t * math.pi) * (1.0 - t)
        fsz = int(self._fsz * sc)
        p.setFont(QFont("Segoe UI", fsz, QFont.Weight.Bold))
        hr = self._bpm
        col = _hr_color(hr) if hr else QColor(255, 255, 255)
        p.setPen(col)
        p.drawText(
            QRectF(0, 20, r.width(), r.height() * 0.35),
            Qt.AlignmentFlag.AlignCenter,
            str(hr) if hr else "--",
        )

        # LIVE BPM
        p.setFont(QFont("Segoe UI", max(11, fsz // 3)))
        p.setPen(QColor(150, 160, 255))
        br = QRectF(0, 20 + r.height() * 0.35 + 4, r.width(), 24)
        p.drawText(br, Qt.AlignmentFlag.AlignCenter, "LIVE  ●  BPM")

        # 传感器状态
        p.setFont(QFont("Segoe UI", max(9, fsz // 4)))
        gc = QColor(80, 220, 120) if self._contact == "佩戴中" else QColor(140, 140, 160)
        p.setPen(gc)
        sr = QRectF(0, br.bottom() + 4, r.width(), 20)
        p.drawText(sr, Qt.AlignmentFlag.AlignCenter, self._contact)

        # 数据来源
        if self._source:
            p.setFont(QFont("Microsoft YaHei", 9))
            p.setPen(QColor(100, 180, 255))
            p.drawText(
                QRectF(0, sr.bottom() + 2, r.width(), 16),
                Qt.AlignmentFlag.AlignCenter,
                f"来源: {self._source}",
            )

        # 底部状态
        p.setFont(QFont("Microsoft YaHei", 10))
        p.setPen(QColor(100, 100, 130))
        p.drawText(
            QRectF(0, r.height() - 22, r.width(), 18),
            Qt.AlignmentFlag.AlignCenter,
            self._status,
        )
        p.end()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(e)
