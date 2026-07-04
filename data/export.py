"""CSV 数据导出。"""

import csv
import time
from typing import List, Tuple


def export_csv(data: List[Tuple[float, int]], filepath: str) -> int:
    """导出心率数据到 CSV 文件，返回写入行数。"""
    count = 0
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "bpm"])
        for ts, bpm in data:
            writer.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)), bpm])
            count += 1
    return count
