"""personas.py — 讀取 system/personas 五角色提示詞（唯讀，AI 不可修改）。

Persona Prompt 由人類維護；本模組僅讀取，不改寫。
"""
import os
from .config import get_env

_BASE = get_env(
    "PERSONA_BASE",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "system", "personas"),
)

# 法庭五角色依序執行順序
PERSONA_ORDER = [
    "advocate",
    "critic",
    "cross_examiner",
    "summarizer",
    "judge",
]


def load(name: str) -> str:
    """讀取單一角色提示詞（唯讀，避免重複讀取全部檔案）。"""
    if name not in PERSONA_ORDER:
        return f"[MISSING_PERSONA] {name}"
    path = os.path.join(os.path.abspath(_BASE), f"{name}.md")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return f"[MISSING_PERSONA] {name}"


def persona_files() -> dict:
    """一次讀取並回傳所有五角色的提示詞字典。"""
    return {name: load(name) for name in PERSONA_ORDER}
