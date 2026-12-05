"""proposals.py — Improvement Proposal Protocol（第 10 節）。

AI 可建立提案（寫入 proposals/pending/），但不得自行移動至 approved/
或直接寫入正式規則（CORE_RULE_003 / 10.2）。
"""
import os
from datetime import datetime

_PENDING_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "proposals", "pending"
)

# 永遠不可修改的唯讀核心禁區前綴（CORE_RULE_002）
_FORBIDDEN_TARGETS = (
    "system/",
    "system\\",
    "memory/constitution.md",
    "memory\\constitution.md",
    "archive/",
    "archive\\",
    "proposals/approved/",
    "proposals\\approved\\",
)


def _next_proposal_id() -> str:
    """產生當日唯一提案編號（PROP-YYYYMMDD-NNN），避免同日提案互相覆蓋。"""
    stamp = datetime.now().strftime("%Y%m%d")
    index = 1
    while os.path.exists(os.path.join(_PENDING_DIR, f"PROP-{stamp}-{index:03d}.md")):
        index += 1
    return f"PROP-{stamp}-{index:03d}"


def create_proposal(
    target_file: str,
    reason: str,
    evidence: str,
    verification_count: int,
    expected_benefit: str,
    risk: str,
    rollback_plan: str,
    suggested_change: str,
    confidence: float,
) -> str:
    # 攔截對永遠唯讀核心檔案的修改提案（CORE_RULE_002 / 007）
    normalized_target = (target_file or "").strip().lstrip("./\\")
    if not normalized_target or normalized_target.startswith(_FORBIDDEN_TARGETS):
        return ""

    proposal_id = _next_proposal_id()
    block = (
        f"## Improvement Proposal\n\n"
        f"- Proposal ID: {proposal_id}\n"
        f"- Target File: {normalized_target}\n"
        f"- Reason: {reason}\n"
        f"- Evidence: {evidence}\n"
        f"- Verification Count: {verification_count}\n"
        f"- Expected Benefit: {expected_benefit}\n"
        f"- Risk: {risk}\n"
        f"- Rollback Plan: {rollback_plan}\n"
        f"- Suggested Change: {suggested_change}\n"
        f"- Confidence: {confidence}\n"
        f"- Status: WAITING HUMAN APPROVAL\n"
    )
    path = os.path.join(_PENDING_DIR, f"{proposal_id}.md")
    try:
        os.makedirs(_PENDING_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(block)
        return path
    except OSError:
        return ""
