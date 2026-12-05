"""gateway.py — 本地 Research Gateway（Layer 6 / 獨立容器 / 零 API-Key）。

設計目標：可完全關閉、可切換離線、零第三方付費／雲端 API-Key，並在受控頻率與
真人監看下，整合本地瀏覽器自動化（Playwright）擷取最新網絡情報。

關鍵政策（CORE_RULE_022 / 026 / 027 / 035）：
- WEB_SEARCH_MODE=OFF → 完全停用外部擷取，回傳 SEARCH_UNAVAILABLE。
- 任何外部擷取都必須 HUMAN_PRESENCE=true（真人監看閘門）；
  ASK 模式另須每筆 `authorized=true`（人工授權）。
- 僅擷取使用者明確提供／授權的目標 URL；絕不自動提交 Google 搜尋、
  絕不擷取 AI Overview DOM、絕不規避 CAPTCHA。
- 受控頻率：WEB_SEARCH_MAX_REQUESTS_PER_MINUTE（保守初始值）。
- 資料最小化：僅傳送公開目標 URL 與必要非敏感 query。
- 本容器不掛載 memory/system/projects 私人 Volume。
"""
import json
import os
import time
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _env(k, default=""):
    return os.environ.get(k, default).strip()


def _today():
    return datetime.now().strftime("%Y-%m-%d")


def _now_iso():
    """擷取時間戳（第 9.10 節要求保留擷取時間）。"""
    return datetime.now().isoformat(timespec="seconds")


class ResearchLimiter:
    """本地限流（受控頻率）。不模仿真人、不規避 CAPTCHA。"""
    def __init__(self):
        self.max_per_min = int(_env("WEB_SEARCH_MAX_REQUESTS_PER_MINUTE", "1") or 1)
        self.window = []
        self.lock = threading.Lock()

    def allow(self) -> bool:
        with self.lock:
            now = time.time()
            self.window = [t for t in self.window if now - t < 60.0]
            if len(self.window) >= self.max_per_min:
                return False
            self.window.append(now)
            return True


class LocalResearchGateway:
    def __init__(self):
        self.mode = _env("WEB_SEARCH_MODE", "OFF").upper()
        self.human_presence = _env("HUMAN_PRESENCE", "false").lower() == "true"
        self.timeout = int(_env("WEB_SEARCH_TIMEOUT_SECONDS", "45") or 45)
        self.max_retries = int(_env("WEB_SEARCH_MAX_RETRIES", "1") or 1)
        self.cache_ttl = int(_env("WEB_SEARCH_CACHE_TTL_HOURS", "24") or 24)
        self.cache_dir = _env("RESEARCH_CACHE_DIR", "/app/web/cache")
        self.max_concurrency = int(_env("WEB_SEARCH_MAX_CONCURRENCY", "1") or 1)
        self.limiter = ResearchLimiter()
        self.cache = {}
        try:
            os.makedirs(self.cache_dir, exist_ok=True)
        except OSError:
            pass

    def research(self, query: str, url: str = "", authorized: bool = False) -> dict:
        # 授權閘門（CORE_RULE_022 / 025 / 026）
        if self.mode == "OFF":
            return {"status": "SEARCH_UNAVAILABLE",
                    "reason": "WEB_SEARCH_MODE=OFF; external capture disabled",
                    "mode": self.mode, "retrieved_at": _today()}
        if not self.human_presence:
            return {"status": "SEARCH_UNAVAILABLE",
                    "reason": "HUMAN_PRESENCE=false; external capture requires human watchdog",
                    "mode": self.mode}
        if self.mode == "ASK" and not authorized:
            return {"status": "REQUEST_HUMAN_SOURCE",
                    "reason": "ASK mode: user must authorize a specific source URL",
                    "mode": self.mode}

        # 僅擷取使用者明確提供的／授權 URL（絕不自動提交搜尋引擎）
        if not url:
            return {"status": "REQUIRES_URL", "reason": "no user-authorized source URL",
                    "mode": self.mode}

        key = url
        now = time.time()
        if key in self.cache and now - self.cache[key][0] < self.cache_ttl * 3600:
            return self.cache[key][1]

        if not self.limiter.allow():
            return {"status": "SEARCH_UNAVAILABLE", "reason": "rate limit (local)",
                    "mode": self.mode}

        # 有限重試：只針對暫時性失敗，最多 self.max_retries 次，並以退避等待。
        attempt = 0
        result = {}
        while attempt <= self.max_retries:
            result = self._capture(url, query)
            if result.get("status") == "OK":
                return result
            attempt += 1
            if attempt <= self.max_retries:
                time.sleep(min(2.0 * attempt, 5.0))
        return result

    def _capture(self, url: str, query: str) -> dict:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page(ignore_https_errors=True)
                page.set_default_timeout(self.timeout * 1000)
                page.goto(url, wait_until="domcontentloaded")
                title = page.title()
                text = page.inner_text("body")[:20000]
                # 來源日期（若有）：只取頁面自身標示的發佈／更新時間，不推測。
                published = ""
                try:
                    published = page.evaluate(
                        "() => { const m = document.querySelector("
                        "'meta[property=\"article:published_time\"],"
                        "meta[name=\"pubdate\"],meta[name=\"date\"]');"
                        " return m ? m.getAttribute('content') : ''; }"
                    ) or ""
                except Exception:  # noqa: BLE001
                    published = ""
                shot = None
                try:
                    shot = os.path.join(self.cache_dir, f"capture_{int(time.time())}.png")
                    page.screenshot(path=shot)
                except Exception:  # noqa: BLE001
                    shot = None
                browser.close()
            result = {
                "status": "OK",
                "mode": self.mode,
                "query": query,
                "source_url": url,
                "source_title": title,
                "source_published": published,
                "captured_text": text,
                "retrieved_at": _now_iso(),
                "screenshot": shot,
            }
            self.cache[url] = (time.time(), result)
            return result
        except Exception as exc:  # noqa: BLE001
            return {"status": "SEARCH_UNAVAILABLE", "reason": str(exc),
                    "mode": self.mode, "source_url": url, "retrieved_at": _now_iso()}



class Handler(BaseHTTPRequestHandler):
    gateway = LocalResearchGateway()

    def _respond(self, code: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """健康檢查：只回報授權模式與真人監看狀態，不含任何私人資料。"""
        self._respond(200, {
            "status": "OK",
            "mode": self.gateway.mode,
            "human_presence": self.gateway.human_presence,
            "max_requests_per_minute": self.gateway.limiter.max_per_min,
            "max_concurrency": self.gateway.max_concurrency,
        })

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            query = payload.get("query", "")
            url = payload.get("url", "")
            authorized = payload.get("authorized", False) in (True, "true", "1")
            if not url:
                self._respond(400, {"status": "REQUIRES_URL",
                                    "reason": "user-authorized source URL required"})
                return
            res = self.gateway.research(query, url, authorized)
            self._respond(200, res)
        except Exception as exc:  # noqa: BLE001
            self._respond(500, {"status": "SEARCH_UNAVAILABLE", "reason": str(exc)})


    def log_message(self, format, *args):  # noqa: A003
        pass


def main():
    port = int(_env("GATEWAY_PORT", "8090") or 8090)
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
