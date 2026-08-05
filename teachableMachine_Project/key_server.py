# -*- coding: utf-8 -*-
"""
key_server.py
- เสิร์ฟหน้าเว็บ (index.html + โมเดล realpose/) ที่ http://localhost:8765/index.html
วิธีใช้:
    pip install keyboard
    python key_server.py
แล้วเปิดเบราว์เซอร์ไปที่  http://localhost:8765/index.html
"""
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

PORT = 8765
ROOT = os.path.dirname(os.path.abspath(__file__))

try:
    import keyboard
except ImportError:
    print("!! ยังไม่ได้ติดตั้งไลบรารี 'keyboard'")
    print("   ให้รันคำสั่ง:  pip install keyboard")
    sys.exit(1)

# ปุ่มที่อนุญาต (กันสั่งปุ่มมั่ว)
ALLOWED = {"w", "s", "a", "d", "space", "up", "down", "left", "right", "enter"}


def do_key(action, key):
    if key not in ALLOWED:
        return f"key ไม่อนุญาต: {key}"
    try:
        if action == "tap":
            keyboard.press_and_release(key)
        elif action == "press":
            keyboard.press(key)          # กดค้าง
        elif action == "release":
            keyboard.release(key)        # ปล่อย
        else:
            return f"action ไม่รู้จัก: {action}"
        print(f"  [{action}] {key}")
        return "ok"
    except Exception as e:
        return f"error: {e}"


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass  # เงียบ log ของ static file

    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/ping":
            self._send(200, "pong")
            return
        if parsed.path == "/key":
            q = parse_qs(parsed.query)
            action = (q.get("action", [""])[0]).lower()
            key = (q.get("key", [""])[0]).lower()
            self._send(200, do_key(action, key))
            return
        # นอกนั้น = เสิร์ฟไฟล์ static ตามปกติ
        return super().do_GET()


def main():
    print("=" * 50)
    print(" Cookie Run Pose Controller")
    print("=" * 50)
    print(f" เปิดเบราว์เซอร์ไปที่:  http://localhost:{PORT}/index.html")
    print(" จากนั้นกด '▶ เริ่มกล้อง'  แล้วคลิกหน้าต่าง LD Player ให้ active")
    print(" กด Ctrl+C เพื่อหยุดเซิร์ฟเวอร์")
    print("=" * 50)
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        # ปล่อยปุ่มค้างทั้งหมดกันค้าง
        for k in ("w", "s", "space"):
            try:
                keyboard.release(k)
            except Exception:
                pass
        print("\nหยุดเซิร์ฟเวอร์แล้ว")


if __name__ == "__main__":
    main()
