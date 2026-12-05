"""gateway_client.py — 呼叫本地 Research Gateway（Layer 6 / 零 API-Key）。

僅提交資料最小化後的 query + 使用者授權的目標 URL。
受 HUMAN_PRESENCE（真人監看）、WEB_SEARCH_MODE（授權閘門）與受控頻率限制。
絕不自動提交搜尋引擎（CORE_RULE_026）。
"""
import json
import urllib.request
import urllib.error
import time
import random
from .config import gateway_url, web_search_mode, search_timeout, search_max_retries


class ResearchClient:
    def __init__(self, url: str = None):
        self.url = (url or gateway_url()).rstrip("/")

    def research(self, query: str, url: str = "", authorized: bool = False) -> dict:
        # 即時讀取最新授權模式，確保使用者切換 OFF 時立即生效
        mode = web_search_mode()

        # 授權閘門：未授權模式 → 完全不呼叫外部擷取
        if mode == "OFF":
            return {
                "status": "SEARCH_UNAVAILABLE",
                "reason": "WEB_SEARCH_MODE=OFF; external capture disabled",
                "mode": mode,
            }
        if mode not in ("ASK", "AUTO_AFTER_OPT_IN"):
            return {
                "status": "SEARCH_UNAVAILABLE",
                "reason": f"unsupported WEB_SEARCH_MODE={mode}",
                "mode": mode,
            }

        # ASK 模式未授權 → 要求真人提供授權來源
        if mode == "ASK" and not authorized:
            return {
                "status": "REQUEST_HUMAN_SOURCE",
                "reason": "ASK mode: user must authorize a specific source URL",
                "mode": mode,
            }

        clean_url = (url or "").strip()
        if not clean_url:
            return {
                "status": "REQUIRES_URL",
                "reason": "no user-authorized source URL",
                "mode": mode,
            }
        if not clean_url.startswith(("http://", "https://")):
            return {
                "status": "SEARCH_UNAVAILABLE",
                "reason": "invalid URL scheme; only http/https allowed",
                "mode": mode,
            }

        payload = {"query": query, "url": clean_url, "authorized": authorized}
        body = json.dumps(payload).encode("utf-8")
        attempts = 0
        max_retries = max(0, search_max_retries())

        while attempts <= max_retries:
            req = urllib.request.Request(
                f"{self.url}/search",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=search_timeout()) as resp:
                    return json.loads(resp.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                if exc.code in (400, 401, 403):
                    return {
                        "status": "SEARCH_UNAVAILABLE",
                        "reason": "authorization/validation error; check gateway policy",
                    }
                attempts += 1
                if attempts > max_retries:
                    break
                # 有限隨機退避（受控頻率，防止密集重試）
                time.sleep(random.uniform(1.0, 2.5))
            except Exception:
                attempts += 1
                if attempts > max_retries:
                    break
                # 有限隨機退避（受控頻率，防止密集重試）
                time.sleep(random.uniform(1.0, 2.5))

        return {
            "status": "SEARCH_UNAVAILABLE",
            "reason": "timeout/network failure after limited retries",
        }
