"""HTTP 服务器 — 接收 iPhone 快捷指令发送的心率数据。"""

import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional
from urllib.parse import urlparse, parse_qs

from PyQt6.QtCore import QObject

from config import HTTP_PORT
from .bridge import HRDataBridge


class HRHandler(BaseHTTPRequestHandler):
    """HTTP 请求处理器。

    支持的 URL 格式：
      GET  /HR?bpm=75
      GET  /HR?hr=75
      GET  /75
      GET  /?bpm=75&source=iphone
      POST /HR  body: {"bpm": 75}
    """
    bridge: Optional[HRDataBridge] = None

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.strip("/")
        params = parse_qs(parsed.query)
        bpm = None

        # 从查询参数获取
        if "bpm" in params:
            try:
                bpm = int(params["bpm"][0])
            except ValueError:
                pass
        elif "hr" in params:
            try:
                bpm = int(params["hr"][0])
            except ValueError:
                pass

        # 从路径获取（如 /75）
        if bpm is None and path:
            try:
                v = int(path)
                if 20 <= v <= 250:
                    bpm = v
            except ValueError:
                pass

        # JSON body
        if bpm is None:
            try:
                length = int(self.headers.get("Content-Length", 0))
                if length > 0:
                    body = json.loads(self.rfile.read(length))
                    bpm = int(body.get("bpm", body.get("hr", 0)))
            except Exception:
                pass

        if bpm and 20 <= bpm <= 250:
            source = params.get("source", ["iPhone"])[0]
            if HRHandler.bridge:
                HRHandler.bridge.hr_received.emit(bpm, source)
            self._ok(f'{{"ok":true,"bpm":{bpm}}}')
        else:
            self._ok('{"ok":false,"error":"invalid bpm, use ?bpm=NNN"}')

    def do_POST(self):
        """POST /HR  body: {"bpm": 75} 或 {"hr": 75}"""
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length)) if length > 0 else {}
            bpm = int(body.get("bpm", body.get("hr", 0)))
            source = body.get("source", "iPhone")
            if 20 <= bpm <= 250:
                if HRHandler.bridge:
                    HRHandler.bridge.hr_received.emit(bpm, source)
                self._ok(f'{{"ok":true,"bpm":{bpm}}}')
            else:
                self._ok('{"ok":false,"error":"bpm out of range"}')
        except Exception as e:
            self._ok(f'{{"ok":false,"error":"{e}"}}')

    def _ok(self, body: str):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, format, *args):
        pass  # 静默 HTTP 日志


class HRHTTPServer:
    """后台 HTTP 服务器线程。"""

    def __init__(self, bridge: HRDataBridge, port: int = HTTP_PORT):
        self.bridge = bridge
        self.port = port
        self._server: Optional[HTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    def start(self):
        HRHandler.bridge = self.bridge
        self._server = HTTPServer(("0.0.0.0", self.port), HRHandler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self):
        if self._server:
            self._server.shutdown()
