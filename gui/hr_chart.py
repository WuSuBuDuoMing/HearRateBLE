"""实时心率曲线图 — 基于 pyqtgraph。"""

import time
from typing import List, Tuple

try:
    import pyqtgraph as pg
    from pyqtgraph import PlotWidget, PlotDataItem
    HAS_PYQTGRAPH = True
except ImportError:
    HAS_PYQTGRAPH = False

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtGui import QColor
from config import HR_ZONES


class HRChart(QWidget):
    """实时心率曲线。如果 pyqtgraph 不可用则显示降级文本。"""

    def __init__(self, max_points: int = 300):
        super().__init__()
        self._max_points = max_points
        self._times: List[float] = []
        self._bpms: List[int] = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        if HAS_PYQTGRAPH:
            self._plot = PlotWidget()
            self._plot.setBackground(QColor(15, 15, 30))
            self._plot.showGrid(x=False, y=True, alpha=0.3)
            self._plot.setLabel("left", "BPM")
            self._plot.hideAxis("bottom")
            self._plot.setYRange(40, 200)
            self._plot.setMinimumHeight(100)

            self._curve = self._plot.plot(pen=pg.mkPen(QColor(74, 108, 247), width=2))
            layout.addWidget(self._plot)
            self._has_chart = True
        else:
            self._label = QLabel("心率曲线 (安装 pyqtgraph 启用)")
            self._label.setStyleSheet("color: #666; font-size: 11px;")
            from PyQt6.QtCore import Qt as _Qt
            self._label.setAlignment(_Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(self._label)
            self._has_chart = False

    def append(self, bpm: int):
        now = time.time()
        self._times.append(now)
        self._bpms.append(bpm)
        if len(self._bpms) > self._max_points:
            self._times = self._times[-self._max_points:]
            self._bpms = self._bpms[-self._max_points:]
        self._refresh()

    def set_data(self, data: List[Tuple[float, int]]):
        if not data:
            return
        self._times = [t for t, _ in data[-self._max_points:]]
        self._bpms = [b for _, b in data[-self._max_points:]]
        self._refresh()

    def _refresh(self):
        if not self._has_chart:
            return
        # 显示最近 60 秒的数据
        cutoff = time.time() - 60
        ts = [t for t in self._times if t >= cutoff]
        bs = self._bpms[-len(ts):]
        if ts:
            self._curve.setData(ts, bs)

    def clear(self):
        self._times.clear()
        self._bpms.clear()
        if self._has_chart:
            self._curve.setData([], [])
