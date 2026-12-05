"""privacy_filter.py — 資料最小化 Privacy Filter（CORE_RULE_023）。

只保留搜尋所需的最少公開關鍵字，移除私人／敏感內容。不會輸出整份對話或記憶。
"""
import re

_SENSITIVE_PATTERNS = [
    # Email 地址
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    # 香港電話號碼（含 +852-12345678 或 8 位本地號碼）
    r"(?:\+?852[-.\s]?)?\b[235689]\d{3}[-.\s]?\d{4}\b",
    # 區域內網 IP
    r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3))\.\d{1,3}\.\d{1,3}\b",
    # Windows 本機使用者路徑
    r"[A-Za-z]:\\Users\\[^\s\\]+",
    # AWS 金鑰前綴
    r"\bAKIA[0-9A-Z]{16}\b",
    # 常見 API Token 前綴
    r"\b(?:sk-|ghp_|gho_|glpat-|AIza)[A-Za-z0-9_-]{12,}\b",
    # 高熵混合隨機金鑰（放行純大寫常數）
    r"\b(?=[A-Za-z0-9_-]*[a-z])(?=[A-Za-z0-9_-]*[A-Z])(?=[A-Za-z0-9_-]*\d)[A-Za-z0-9_-]{24,}\b",
]


def is_sensitive(text: str) -> bool:
    for pat in _SENSITIVE_PATTERNS:
        if re.search(pat, text or ""):
            return True
    return False


def strip_sensitive(text: str) -> str:
    cleaned = text or ""
    for pat in _SENSITIVE_PATTERNS:
        cleaned = re.sub(pat, "[REDACTED]", cleaned)
    return cleaned


def build_minimal_query(user_input: str) -> str:
    """產生資料最小化的搜尋查詢：取核心關鍵片段、去除敏感項、嚴格限制長度。"""
    cleaned = strip_sensitive(user_input)
    if is_sensitive(cleaned):
        cleaned = "[REDACTED]"
    # 只保留前 2 個有意義片段，避免整份對話外送
    tokens = re.split(r"[\n\r\t]+", cleaned)
    tokens = [t.strip() for t in tokens if t.strip() and "[REDACTED]" not in t]
    # 嚴格資料最小化：僅保留核心查詢字眼（上限 150 字元）
    kept = " ".join(t[:100] for t in tokens[:2])
    return kept[:150].strip()
