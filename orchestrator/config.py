"""config.py — 讀取環境設定並集中管理。

遵守 CORE_RULE_022 / 027：外部資料經本地 Research Gateway
（零 API-Key、真人監看、受控頻率）擷取，不寫入任何 Prompt / Memory / Log。
"""
import os
from datetime import datetime


def get_env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def main_model() -> str:
    return get_env("OLLAMA_MAIN_MODEL", "")


def ollama_base_url() -> str:
    return get_env("OLLAMA_BASE_URL", "http://ollama:11434")


def gateway_url() -> str:
    return get_env("GATEWAY_URL", "http://research-gateway:8090")


def web_search_mode() -> str:
    return get_env("WEB_SEARCH_MODE", "OFF").upper()


def search_timeout() -> int:
    try:
        return int(get_env("WEB_SEARCH_TIMEOUT_SECONDS", "45"))
    except ValueError:
        return 45


def search_max_retries() -> int:
    try:
        return int(get_env("WEB_SEARCH_MAX_RETRIES", "1"))
    except ValueError:
        return 1


def sampling_params() -> dict:
    """讀取推論取樣參數，若格式異常則安全回退至防迴圈建議預設值。"""
    try:
        ctx = int(get_env("OLLAMA_CTX", "8192") or 8192)
    except ValueError:
        ctx = 8192

    try:
        temp = float(get_env("OLLAMA_TEMPERATURE", "0.6") or 0.6)
    except ValueError:
        temp = 0.6

    try:
        penalty = float(get_env("OLLAMA_REPEAT_PENALTY", "1.12") or 1.12)
    except ValueError:
        penalty = 1.12

    return {"num_ctx": ctx, "temperature": temp, "repeat_penalty": penalty}


def log(msg: str) -> None:
    """統一格式印出帶有本地時間戳記的即時日誌。"""
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)
