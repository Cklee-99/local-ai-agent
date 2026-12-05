"""ollama_client.py — 經 HTTP 呼叫本地 Ollama 推理端（stdlib urllib，無額外依賴）。

單一模型底座（Layer 1 / 第 9.1 節）：所有角色共用同一模型，依序呼叫，
避免五個請求同時競爭 GPU / VRAM。
自動剝離 <think> 隱藏推理區塊，嚴格落實思考與記憶隔離（CORE_RULE_005）。
"""
import json
import re
import time
import urllib.request
from .config import ollama_base_url, sampling_params, main_model, log

# 匹配思考模型輸出的 <think>...</think> 內部推理草稿
_THINK_BLOCK_PATTERN = re.compile(r"<think>(.*?)</think>\s*", re.DOTALL | re.IGNORECASE)


def _extract_thinking(text: str) -> str:
    """擷取 <think> 內部的推理草稿，僅供除錯日誌觀察，不寫入系統記憶。"""
    if not text:
        return ""
    match = _THINK_BLOCK_PATTERN.search(text)
    if match:
        return match.group(1).strip()
    # 若模型因達到上限被截斷而只留下未閉合的 <think>，一併擷取出來
    if "<think>" in text.lower():
        parts = re.split(r"<think>", text, maxsplit=1, flags=re.IGNORECASE)
        if len(parts) > 1:
            return parts[1].strip()
    return ""


def _strip_thinking(text: str) -> str:
    """剝離隱藏推理過程，僅保留最終可驗證結論（CORE_RULE_005）。"""
    cleaned = _THINK_BLOCK_PATTERN.sub("", text or "")
    if "<think>" in cleaned.lower():
        cleaned = re.split(r"<think>", cleaned, flags=re.IGNORECASE)[0]
    return cleaned.strip()


class OllamaClient:
    def __init__(self, base: str = None, timeout: int = 600):
        self.base = (base or ollama_base_url()).rstrip("/")
        self.timeout = timeout

    def chat(self, system: str, message: str, model: str = None) -> str:
        target_model = model or main_model()
        if not target_model:
            return "[NO_MODEL] OLLAMA_MAIN_MODEL 未設定；需先完成硬體評估並 pull 主力模型（第 16 節）。"

        log(f"[Ollama] ⏳ 正在呼叫模型 {target_model} 進行推理...")
        t0 = time.time()

        payload = {
            "model": target_model,
            "prompt": message,
            "system": system,
            "stream": False,
            "options": sampling_params(),
        }
        url = f"{self.base}/api/generate"

        for attempt in range(3):
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                    raw_response = str(body.get("response", ""))

                    # 1. 優先讀取新版 Ollama 獨立的 "thinking" 欄位；若無則嘗試從 <think> 標籤擷取
                    thinking_text = str(body.get("thinking", "")).strip() or _extract_thinking(raw_response)
                    if thinking_text:
                        print(f"\n{'='*20} 🧠 DeepSeek 思考過程 {'='*20}", flush=True)
                        print(thinking_text, flush=True)
                        print(f"{'='*56}\n", flush=True)

                    # 2. 嚴格剝離 <think>，只回傳乾淨結論給系統（落實 CORE_RULE_005）
                    clean_response = _strip_thinking(raw_response)
                    log(f"[Ollama] ✅ 推理完成！耗時 {time.time() - t0:.1f} 秒，最終回應 {len(clean_response)} 字元")
                    return clean_response
            except Exception as exc:
                log(f"[Ollama] ⚠️ 第 {attempt + 1} 次嘗試失敗：{exc}")
                if attempt < 2:
                    time.sleep(3)
                else:
                    log(f"[Ollama] ❌ 發生錯誤，已達重試上限：{exc}")
                    return f"[OLLAMA_ERROR] {exc}"

    def is_configured(self) -> bool:
        return bool(main_model())
