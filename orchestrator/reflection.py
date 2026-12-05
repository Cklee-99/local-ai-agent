"""reflection.py — Reflection Engine（第 8 節）。

每輪回答完成後進行簡短結果檢查，只記錄可觀察的問題、證據、影響與下一步。
不得記錄隱藏推理草稿。無改善價值 → 輸出 NO IMPROVEMENT REQUIRED。
"""
import re
from .memory import append_reflection

# 精準鎖定系統級異常標記與明確失敗訊號，避免一般技術討論誤觸發
_ERROR_PATTERN = re.compile(
    r"(REASONING SATURATED|SEARCH_UNAVAILABLE|\[NO_MODEL\]|Error:|失敗[：:]|異常[：:]|traceback)",
    re.I,
)

def evaluate(context, observation, evidence, impact, follow_up, status="DRAFT") -> str:
    if not observation or observation.strip().lower() == "no improvement required":
        return "NO IMPROVEMENT REQUIRED"
    append_reflection(context, observation, evidence, impact, follow_up, status)
    return "REFLECTION_RECORDED"


def finalize(result_text: str, context: str) -> str:
    """根據執行結果產生簡潔可追溯的反思摘要（絕不寫入推理草稿）。"""
    match = _ERROR_PATTERN.search(result_text or "")
    if not match:
        return "NO IMPROVEMENT REQUIRED"

    # 僅截取觸發異常的極短片段作為可追溯證據（限制 80 字內）
    start = max(0, match.start() - 20)
    snippet = (result_text[start : match.end() + 60]).replace("\n", " ").strip()

    observation = f"執行輸出偵測到系統異常訊號（{match.group(0)}），建議查證流程或參數。"
    evidence = f"輸出片段：{snippet}"
    impact = "回應完整性或系統執行準確性可能受影響"
    follow_up = "檢視對應模組 Log 並視需要建立改善提案（待人工審批）"
    return evaluate(context, observation, evidence, impact, follow_up)
