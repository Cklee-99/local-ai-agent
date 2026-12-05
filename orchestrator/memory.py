"""memory.py — 記憶讀寫。遵守第 5 節 SELF_MODIFICATION_LIMIT。

可直接 Append：memory/reflections.md、memory/scratchpad.md
其他記憶檔案只能讀取（提案寫入由外部審批流程處理）。
"""
import os
import re
from datetime import datetime
from .config import get_env

# 防呆過濾：確保任何隱藏推理標籤絕不寫入長期記憶（CORE_RULE_005）
_THINK_STRIP = re.compile(r"<think>.*?</think>\s*", re.DOTALL | re.IGNORECASE)


def get_memory_base() -> str:
    default = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "memory")
    return os.path.abspath(get_env("MEMORY_BASE", default))


_MEMORY_BASE = get_memory_base()


def read(name: str) -> str:
    """僅允許唯讀讀取 memory/ 目錄內的檔案，防止路徑遍歷越界。"""
    base = get_memory_base()
    target = os.path.abspath(os.path.join(base, name or ""))
    if not target.startswith(base + os.sep):
        return ""
    try:
        with open(target, "r", encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def append(rel_path: str, block: str) -> bool:
    """僅允許 append 至 reflections.md / scratchpad.md（第 5.1 節）。"""
    allowed = {"reflections.md", "scratchpad.md"}
    if rel_path not in allowed:
        return False

    cleaned = _THINK_STRIP.sub("", block or "").strip()
    if not cleaned:
        return False

    base = get_memory_base()
    path = os.path.join(base, rel_path)
    try:
        os.makedirs(base, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n" + cleaned + "\n")
        return True
    except OSError:
        return False


def append_reflection(context, observation, evidence, impact, follow_up, status="DRAFT"):
    ref = (
        f"\n## Reflection {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        f"- Context: {context}\n"
        f"- Observation: {observation}\n"
        f"- Evidence: {evidence}\n"
        f"- Impact: {impact}\n"
        f"- Follow-up: {follow_up}\n"
        f"- Status: {status}\n"
    )
    return append("reflections.md", ref)
