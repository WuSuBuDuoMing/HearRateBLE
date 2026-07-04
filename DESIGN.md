# BLE Heart Rate Monitor - Design Document

## 项目概述

BLE 心率监测桌面应用 v4.0 — 双模式版（BLE + HTTP）

支持两种心率数据源：
- **模式 1: BLE 直连** — 扫描标准蓝牙心率设备（心率带、手环等，UUID 0x180D）
- **模式 2: HTTP 接收** — iPhone 快捷指令读取 Apple Watch 心率，通过局域网发送到本软件

```
  Apple Watch  ──HealthKit──>  iPhone 快捷指令  ──HTTP/WiFi──>  PC 桌面端 (:8888)
  心率带/手环  ──BLE 0x180D──>                          PC 桌面端
```

## 架构设计

### 模块划分（v5.0 模块化）

```
HeartRateBLE/
├── main.py              # 入口
├── config.py            # 全局配置常量
├── ble/
│   ├── __init__.py
│   ├── scanner.py       # BLE 扫描器 (Scanner QThread)
│   └── worker.py        # BLE 连接 & 心率数据解析 (BLEWorker QThread)
├── http/
│   ├── __init__.py
│   ├── server.py        # HTTP 服务器 + Handler
│   └── bridge.py        # HRDataBridge 信号桥梁
├── data/
│   ├── __init__.py
│   ├── history.py       # 心率历史数据存储 (环形缓冲)
│   └── export.py        # CSV 导出
├── gui/
│   ├── __init__.py
│   ├── main_window.py   # MainWindow
│   ├── hr_display.py    # HRDisplay 心率数字显示
│   ├── hr_chart.py      # HRChart 实时心率曲线 (pyqtgraph)
│   ├── scan_dialog.py   # BLE 扫描对话框
│   ├── settings_panel.py # 设置面板
│   └── iphone_dialog.py # iPhone 设置教程
├── requirements.txt
├── build.spec           # PyInstaller 打包配置
└── apple_watch_setup.txt
```

### 核心组件

| 组件 | 职责 | 线程 |
|------|------|------|
| MainWindow | UI 主框架、事件分发 | 主线程 |
| HRDisplay | 心率数字、脉冲动画、状态 | 主线程 |
| HRChart | 实时心率曲线图 | 主线程 |
| Scanner | BLE 设备扫描 | QThread |
| BLEWorker | BLE 连接管理、数据接收、自动重连 | QThread + asyncio |
| HRHTTPServer | HTTP 服务器，接收 iPhone 数据 | daemon Thread |
| HRDataBridge | HTTP→Qt 信号桥 | QObject (主线程) |
| HRHistory | 环形缓冲区，存储最近 N 个数据点 | 主线程 |

## 数据流

```
BLE 设备 ──notify──> BLEWorker._on_hr() ──signal──> MainWindow._on_ble_hr()
                                                       │
                                                       v
iPhone ──HTTP GET──> HRHandler.do_GET() ──signal──> MainWindow._on_http_hr()
                                                       │
                                                       v
                                              HRDisplay.set_bpm()    更新数字
                                              HRChart.append(bpm)    更新曲线
                                              HRHistory.append(bpm)  存储历史
```

## 技术栈

- Python 3.10+
- PyQt6 >= 6.6.0
- bleak >= 0.21.0 (BLE)
- pyqtgraph >= 0.13.0 (实时图表)
- PyInstaller (打包)

## 当前已知问题 & 改进方向

### 已实现
- [x] BLE 直连 + HTTP 双模式
- [x] BLE 自动重连（指数退避）
- [x] 脉冲动画效果
- [x] 系统托盘、最小化到托盘
- [x] 自定义背景色、字号
- [x] Apple Watch 快捷指令教程

### 改进中 (v5.0)
- [x] 模块化拆分（从 1137 行单文件拆分为 6 个模块）
- [ ] 实时心率曲线图 (pyqtgraph)
- [ ] 心率统计数据（平均/最高/最低/区间分布）
- [ ] CSV 数据导出
- [x] 心率区间颜色（热身/燃脂/有氧/无氧/极限）
- [ ] PyInstaller 打包配置

### 未来规划
- [ ] SQLite 持久化存储
- [ ] 多设备同时连接
- [ ] 心率报警阈值（声音/桌面通知）
- [ ] 运动记录会话（开始/暂停/结束）
- [ ] 国际化 (i18n)

---

## 优化记录

### 2026-06-27 — 第一轮优化

| 类别 | 改进项 | 状态 |
|------|--------|------|
| 架构 | 模块化拆分（1137行单文件 → 6模块） | ✅ 完成 |
| 架构 | config.py 全局配置集中管理 | ✅ 完成 |
| 架构 | ble/ BLE扫描和连接模块 | ✅ 完成 |
| 架构 | http/ HTTP服务器和信号桥 | ✅ 完成 |
| 架构 | data/ 历史数据和导出 | ✅ 完成 |
| 架构 | gui/ GUI组件模块 | ✅ 完成 |
| 文档 | DESIGN.md 设计文档（117行） | ✅ 完成 |
| 语法 | 12个Python文件全部通过ast.parse验证 | ✅ 完成 |
