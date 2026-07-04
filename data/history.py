"""心率历史数据管理 — 环形缓冲区 + 统计。"""

import time
from typing import List, Tuple
from config import HISTORY_MAX


class HRHistory:
    """环形缓冲区，存储最近 N 个心率数据点 (time, bpm)。"""

    def __init__(self, maxlen: int = HISTORY_MAX):
        self._data: List[Tuple[float, int]] = []
        self._maxlen = maxlen

    def append(self, bpm: int):
        now = time.time()
        self._data.append((now, bpm))
        if len(self._data) > self._maxlen:
            self._data = self._data[-self._maxlen:]

    def get_all(self) -> List[Tuple[float, int]]:
        return list(self._data)

    def get_recent(self, seconds: float = 60) -> List[Tuple[float, int]]:
        cutoff = time.time() - seconds
        return [(t, b) for t, b in self._data if t >= cutoff]

    @property
    def count(self) -> int:
        return len(self._data)

    @property
    def avg(self) -> float:
        if not self._data:
            return 0
        return sum(b for _, b in self._data) / len(self._data)

    @property
    def max_hr(self) -> int:
        if not self._data:
            return 0
        return max(b for _, b in self._data)

    @property
    def min_hr(self) -> int:
        if not self._data:
            return 0
        return min(b for _, b in self._data)

    def clear(self):
        self._data.clear()
