"""设置面板 — 字号、背景色、断开/扫描操作。"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSlider, QSpinBox, QFrame, QColorDialog,
)

from config import DEFAULT_FONT, MIN_FONT, MAX_FONT, DEFAULT_BG


class SettingsPanel(QWidget):
    disconnect_clicked = pyqtSignal()
    rescan_clicked = pyqtSignal()
    font_changed = pyqtSignal(int)
    color_changed = pyqtSignal(QColor)
    reset_clicked = pyqtSignal()
    closed = pyqtSignal()
    export_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._color = DEFAULT_BG

        v = QVBoxLayout(self)
        v.setContentsMargins(20, 16, 20, 16)
        v.setSpacing(10)

        hr = QHBoxLayout()
        t = QLabel("⚙  设置")
        t.setStyleSheet("color: #fff; font-size: 16px; font-weight: bold;")
        hr.addWidget(t)
        hr.addStretch()
        cl = QPushButton("✕")
        cl.setFixedSize(30, 30)
        cl.setStyleSheet(
            "QPushButton { background: transparent; color: #aaa; border: none; "
            "font-size: 18px; } QPushButton:hover { color: #fff; }"
        )
        cl.clicked.connect(self.closed.emit)
        hr.addWidget(cl)
        v.addLayout(hr)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("color: #444;")
        v.addWidget(line)

        # 操作按钮
        br = QHBoxLayout()
        dc = QPushButton("\U0001f50c  断开")
        dc.setStyleSheet(
            "QPushButton { background: #d9534f; color: white; padding: 9px; }"
            "QPushButton:hover { background: #c9302c; }"
        )
        dc.clicked.connect(self.disconnect_clicked.emit)
        br.addWidget(dc)
        rc = QPushButton("\U0001f504  扫描 BLE")
        rc.setStyleSheet(
            "QPushButton { background: #2e7d32; color: white; padding: 9px; }"
            "QPushButton:hover { background: #1b5e20; }"
        )
        rc.clicked.connect(self.rescan_clicked.emit)
        br.addWidget(rc)
        v.addLayout(br)

        # 导出按钮
        exp = QPushButton("\U0001f4be  导出 CSV")
        exp.setStyleSheet(
            "QPushButton { background: #252540; color: #aaa; padding: 8px; }"
            "QPushButton:hover { background: #353560; color: #ddd; }"
        )
        exp.clicked.connect(self.export_clicked.emit)
        v.addWidget(exp)

        # 字号
        sr = QHBoxLayout()
        sl = QLabel("字号")
        sl.setStyleSheet("color: #bbb; font-size: 12px;")
        sl.setFixedWidth(55)
        sr.addWidget(sl)
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(MIN_FONT, MAX_FONT)
        self._slider.setValue(DEFAULT_FONT)
        self._spin = QSpinBox()
        self._spin.setRange(MIN_FONT, MAX_FONT)
        self._spin.setValue(DEFAULT_FONT)
        self._spin.setFixedWidth(60)
        self._slider.valueChanged.connect(self._spin.setValue)
        self._spin.valueChanged.connect(self._slider.setValue)
        self._slider.valueChanged.connect(self.font_changed.emit)
        sr.addWidget(self._slider, 1)
        sr.addWidget(self._spin)
        v.addLayout(sr)

        # 背景色
        cr = QHBoxLayout()
        cl2 = QLabel("背景色")
        cl2.setStyleSheet("color: #bbb; font-size: 12px;")
        cl2.setFixedWidth(55)
        cr.addWidget(cl2)
        self._cbtn = QPushButton()
        self._cbtn.setFixedSize(100, 30)
        self._update_cbtn()
        self._cbtn.clicked.connect(self._pick)
        cr.addWidget(self._cbtn)
        cr.addStretch()
        v.addLayout(cr)

        v.addWidget(QFrame())

        bbr = QHBoxLayout()
        rb = QPushButton("\U0001f504  恢复默认")
        rb.setStyleSheet(
            "QPushButton { background: #555; color: #eee; padding: 8px; }"
            "QPushButton:hover { background: #666; }"
        )
        rb.clicked.connect(self._reset)
        bbr.addWidget(rb)
        bbr.addStretch()
        db = QPushButton("✅  完成")
        db.setStyleSheet(
            "QPushButton { background: #4a6cf7; color: white; padding: 8px 20px; }"
            "QPushButton:hover { background: #3a5ce5; }"
        )
        db.clicked.connect(self.closed.emit)
        bbr.addWidget(db)
        v.addLayout(bbr)

    def _update_cbtn(self):
        self._cbtn.setStyleSheet(
            f"QPushButton {{ background: {self._color.name()}; border: 2px solid #666; "
            f"border-radius: 6px; }} QPushButton:hover {{ border-color: #aaa; }}"
        )

    def _pick(self):
        c = QColorDialog.getColor(
            self._color, self, "选择背景颜色",
            QColorDialog.ColorDialogOption.ShowAlphaChannel,
        )
        if c.isValid():
            c.setAlpha(self._color.alpha())
            self._color = c
            self._update_cbtn()
            self.color_changed.emit(c)

    def _reset(self):
        self._slider.setValue(DEFAULT_FONT)
        self._color = DEFAULT_BG
        self._update_cbtn()
        self.reset_clicked.emit()
