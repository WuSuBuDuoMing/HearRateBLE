"""iPhone Apple Watch 快捷指令设置教程对话框。"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QFrame,
)

from config import HTTP_PORT


class iPhoneSetupDialog(QDialog):
    """显示 iPhone 快捷指令设置教程。"""

    def __init__(self, ip: str, port: int = HTTP_PORT, parent=None):
        super().__init__(parent)
        self.setWindowTitle("iPhone Apple Watch 心率接收教程")
        self.setFixedSize(520, 580)

        v = QVBoxLayout(self)
        v.setContentsMargins(16, 12, 16, 12)
        v.setSpacing(8)

        t = QLabel("\U0001f4f1  iPhone 快捷指令设置教程")
        t.setStyleSheet("font-size: 15px; font-weight: bold; color: #4a6cf7;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v.addWidget(t)

        # 服务器地址
        addr_frame = QFrame()
        addr_frame.setStyleSheet(
            "background: #252540; border-radius: 8px; padding: 10px;"
        )
        al = QVBoxLayout(addr_frame)
        al.setContentsMargins(12, 8, 12, 8)
        al.addWidget(QLabel("电脑接收地址："))
        addr = QLabel(f"  http://{ip}:{port}/HR?bpm=75")
        addr.setStyleSheet(
            "color: #4aff4a; font-family: Consolas; font-size: 14px; "
            "font-weight: bold;"
        )
        al.addWidget(addr)
        note = QLabel(f"  本机 IP: {ip}  |  端口: {port}")
        note.setStyleSheet("color: #aaa; font-size: 11px;")
        al.addWidget(note)
        v.addWidget(addr_frame)

        # 教程内容
        guide = QTextEdit()
        guide.setReadOnly(True)
        guide.setHtml(
            "<h3 style='color:#ff9800'>步骤 1：创建快捷指令</h3>"
            "<ol>"
            "<li>打开 iPhone「快捷指令」App</li>"
            "<li>点击右上角 <b>+</b> 创建新快捷指令</li>"
            "<li>添加以下操作：</li>"
            "</ol>"
            "<pre style='background:#252540;padding:8px;border-radius:6px;color:#eee'>"
            "① 「查找健康样本」\n"
            "   类型: 心率\n"
            "   排序: 最近\n"
            "   限制: 1 个样本\n\n"
            "② 「获取详细信息」\n"
            "   属性: 值\n\n"
            "③ 「URL」\n"
            f"   URL: http://{ip}:{port}/HR?bpm=[快捷指令结果]\n\n"
            "④ 「获取 URL 内容」\n"
            "   方法: GET\n"
            "</pre>"

            "<h3 style='color:#ff9800'>步骤 2：设置自动化（每 5 秒）</h3>"
            "<ol>"
            "<li>快捷指令 → 自动化 → 新建个人自动化</li>"
            "<li>选择 <b>特定时间</b> → 每天 → 设为当前时间</li>"
            "<li>添加操作 → 运行快捷指令 → 选择刚创建的</li>"
            "<li>取消勾选「运行前询问」→ 完成</li>"
            "</ol>"
            "<p style='color:#aaa;font-size:11px'>"
            "\U0001f4a1 提示：也可使用「每分钟」触发，或配合「健康」App 自动化</p>"

            "<h3 style='color:#ff9800'>步骤 3：验证</h3>"
            "<p>在 iPhone Safari 中访问以下地址测试：</p>"
            f"<pre style='background:#252540;padding:6px;border-radius:6px;color:#4aff4a'>"
            f"http://{ip}:{port}/HR?bpm=80</pre>"
            "<p>如果本软件显示 80 BPM，说明连接成功！</p>"
        )
        v.addWidget(guide, 1)

        cb = QPushButton("✅ 我知道了")
        cb.setStyleSheet(
            "QPushButton { background: #4a6cf7; color: white; padding: 10px; }"
            "QPushButton:hover { background: #3a5ce5; }"
        )
        cb.clicked.connect(self.accept)
        v.addWidget(cb)
