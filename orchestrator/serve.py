"""serve.py — 輕量 HTTP 端點，供 Open WebUI / n8n 連接 Orchestrator。

僅提供受控的 /process 介面；須在人工批准閘門後執行破壞性操作。
"""
import json
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .orchestrator import Orchestrator
from .config import log


class Handler(BaseHTTPRequestHandler):
    orch = Orchestrator()

    def _respond(self, code: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        # 1. 加上 charset=utf-8，徹底根治 PowerShell 與各類客戶端的中文亂碼
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            # 改用 utf-8-sig，自動忽略 Windows PowerShell 附加的 UTF-8 BOM 隱藏標記
            payload = json.loads(self.rfile.read(length).decode("utf-8-sig"))
            task = payload.get("task", "")
            goal = payload.get("goal", "")
            extra = payload.get("extra_info", "")
            log(f"[Server] 📥 收到新請求，目標：{goal or '(未指定)'}")
            result = self.orch.process(task, goal, extra)
            log(f"[Server] 📤 請求處理完成，路由結果：{result.get('route')}")
            self._respond(200, result)
        except Exception as exc:  # noqa: BLE001
            # 2. 發生錯誤時將完整報錯印出到 docker logs，方便除錯
            log(f"[Server] ❌ 處理請求時發生例外錯誤：{exc}")
            traceback.print_exc()
            self._respond(500, {"error": str(exc)})

    def log_message(self, format, *args):  # noqa: A003
        # 3. 恢復標準 HTTP 請求紀錄輸出
        log(f"[HTTP] {self.address_string()} - {format % args}")


def main():
    port = int(os.environ.get("ORCHESTRATOR_PORT", "8091"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    log(f"[Server] 🚀 Orchestrator 服務已啟動，正在監聽 Port {port}...")
    server.serve_forever()


if __name__ == "__main__":
    main()
