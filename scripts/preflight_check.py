#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""啟動前一鍵體檢（Preflight Check）。

用途：在 `docker compose up -d` 之前，用白話繁體中文告訴零基礎使用者
「哪裡還沒準備好」，避免啟動後才發現模型沒填、Docker 沒開、索引不一致。

使用方式（於專案根目錄執行）：
    python scripts/preflight_check.py

設計原則：
- 僅使用 Python 標準函式庫，不裝任何第三方套件。
- 唯讀：不修改 `.env`、不啟動容器、不動記憶檔。
- 結束碼：0 = 全部通過（可能有黃燈提醒）；1 = 存在紅燈需處理。
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
ENV_EXAMPLE_PATH = ROOT / ".env.example"

OK = "綠燈"
WARN = "黃燈"
FAIL = "紅燈"

REQUIRED_PATHS = [
    ("system/system_prompt.md", "系統主提示詞"),
    ("system/core_rules.md", "核心規則"),
    ("system/security_rules.md", "安全規則"),
    ("system/personas/advocate.md", "正方角色提示詞"),
    ("system/personas/critic.md", "反方角色提示詞"),
    ("system/personas/cross_examiner.md", "交叉詰問角色提示詞"),
    ("system/personas/summarizer.md", "總結者角色提示詞"),
    ("system/personas/judge.md", "法官角色提示詞"),
    ("memory/knowledge.md", "長期知識記憶"),
    ("memory/projects.md", "專案狀態記憶"),
    ("memory/reflections.md", "反省紀錄"),
    ("memory/rules.md", "規則記憶"),
    ("memory/scratchpad.md", "工作筆記"),
    ("memory/constitution.md", "核心憲法摘要"),
    ("memory/state_snapshot.md", "狀態快照範本"),
    ("proposals/approval_queue.md", "提案審批索引"),
    ("proposals/pending", "待審提案目錄"),
    ("proposals/approved", "已核准提案目錄"),
    ("proposals/rejected", "已駁回提案目錄"),
    ("debate/runs", "法庭案件紀錄目錄"),
    ("web/search_policy.md", "受控擷取政策"),
    ("workflows", "n8n 工作流模板目錄"),
    ("docker-compose.yml", "容器編排定義"),
]

results: list[tuple[str, str, str]] = []


def record(level: str, title: str, detail: str = "") -> None:
    """記錄一項檢查結果。"""
    results.append((level, title, detail))


def read_env(path: Path) -> dict[str, str]:
    """讀取 .env 為字典（忽略註解與空行，去除引號）。"""
    data: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            data[key] = value
    return data


def run_cmd(args: list[str], timeout: int = 25) -> tuple[int, str]:
    """執行外部指令並回傳（結束碼, 合併輸出）。找不到指令時回傳 (-1, 訊息)。"""
    try:
        completed = subprocess.run(
            args,
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        return -1, f"找不到指令：{args[0]}"
    except subprocess.TimeoutExpired:
        return -1, f"指令逾時（>{timeout} 秒）：{' '.join(args)}"
    output = (completed.stdout or "") + (completed.stderr or "")
    return completed.returncode, output.strip()


def check_env_file() -> dict[str, str]:
    """檢查 .env 是否存在，並回傳解析後的設定。"""
    if not ENV_PATH.is_file():
        hint = "請先複製 `.env.example` 為 `.env`（Copy-Item .env.example .env）。"
        if not ENV_EXAMPLE_PATH.is_file():
            hint += " 另外找不到 `.env.example`，請確認專案檔案完整。"
        record(FAIL, ".env 環境設定檔", hint)
        return {}
    record(OK, ".env 環境設定檔", "已存在。")
    return read_env(ENV_PATH)


def check_model(env: dict[str, str]) -> None:
    """檢查主力模型是否已填寫。"""
    model = env.get("OLLAMA_MAIN_MODEL", "").strip()
    if not model:
        record(
            FAIL,
            "OLLAMA_MAIN_MODEL（主力模型）",
            "目前是空的。請在 `.env` 填入模型 tag，"
            "並執行 `docker compose exec ollama ollama pull <模型 tag>`，"
            "再 `docker compose up -d orchestrator`。",
        )
        return
    record(OK, "OLLAMA_MAIN_MODEL（主力模型）", f"已設定為 {model}。")


def check_search_policy(env: dict[str, str]) -> None:
    """檢查連網政策的兩個閘門。"""
    mode = env.get("WEB_SEARCH_MODE", "OFF").strip().upper() or "OFF"
    presence = env.get("HUMAN_PRESENCE", "false").strip().lower()

    if mode not in {"OFF", "ASK", "AUTO_AFTER_OPT_IN"}:
        record(
            FAIL,
            "WEB_SEARCH_MODE（連網政策）",
            f"目前值「{mode}」不是合法選項，請改為 OFF、ASK 或 AUTO_AFTER_OPT_IN。",
        )
        return

    if mode == "OFF":
        record(OK, "WEB_SEARCH_MODE（連網政策）", "OFF：純離線安全預設，不會對外擷取。")
    else:
        record(
            WARN,
            "WEB_SEARCH_MODE（連網政策）",
            f"目前為 {mode}（非預設）。僅在你確實需要查證外部網址時才保持此設定。",
        )

    if mode != "OFF" and presence != "true":
        record(
            FAIL,
            "HUMAN_PRESENCE（真人監看）",
            f"連網模式為 {mode}，但 HUMAN_PRESENCE 為「{presence}」；"
            "兩者必須同時成立才會擷取，請設為 true 或把 WEB_SEARCH_MODE 改回 OFF。",
        )
    elif presence == "true":
        record(OK, "HUMAN_PRESENCE（真人監看）", "true：你正在旁邊監看受控擷取。")
    else:
        record(OK, "HUMAN_PRESENCE（真人監看）", "false：符合純離線預設。")


def check_context(env: dict[str, str]) -> None:
    """檢查推論參數是否落在規格建議範圍。"""
    raw = env.get("OLLAMA_CTX", "8192").strip() or "8192"
    try:
        ctx = int(raw)
    except ValueError:
        record(FAIL, "OLLAMA_CTX（上下文長度）", f"目前值「{raw}」不是整數。")
        return
    if 8192 <= ctx <= 32768:
        record(OK, "OLLAMA_CTX（上下文長度）", f"{ctx}：在合理範圍（8192–32768，8GB VRAM 建議 8192）。")
    else:
        record(
            WARN,
            "OLLAMA_CTX（上下文長度）",
            f"{ctx}：偏離建議範圍 8192–32768，過大易爆 VRAM，過小易截斷。",
        )


def check_temperature(env: dict[str, str]) -> None:
    """檢查採樣溫度是否落在防幻覺建議範圍。"""
    raw = env.get("OLLAMA_TEMPERATURE", "0.6").strip() or "0.6"
    try:
        temp = float(raw)
    except ValueError:
        record(FAIL, "OLLAMA_TEMPERATURE（採樣溫度）", f"目前值「{raw}」不是數字。")
        return
    if 0.1 <= temp <= 0.7:
        record(OK, "OLLAMA_TEMPERATURE（採樣溫度）", f"{temp}：落在嚴謹推理建議範圍（0.1–0.7）。")
    else:
        record(
            WARN,
            "OLLAMA_TEMPERATURE（採樣溫度）",
            f"{temp}：偏高或過低（R1 推理模型建議 0.5–0.6，過高易產生技術幻覺）。",
        )


def check_paths() -> None:
    """檢查關鍵檔案與執行期目錄是否存在。"""
    missing = [f"{path}（{desc}）" for path, desc in REQUIRED_PATHS if not (ROOT / path).exists()]
    if missing:
        record(FAIL, "關鍵檔案與目錄", "缺少：" + "、".join(missing))
    else:
        record(OK, "關鍵檔案與目錄", f"{len(REQUIRED_PATHS)} 項全部就位。")

    placeholders = [
        "memory/.gitkeep",
        "proposals/pending/.gitkeep",
        "proposals/approved/.gitkeep",
        "proposals/rejected/.gitkeep",
        "debate/runs/.gitkeep",
        "web/cache/.gitkeep",
        "web/logs/.gitkeep",
    ]
    absent = [p for p in placeholders if not (ROOT / p).is_file()]
    if absent:
        record(
            WARN,
            "空目錄佔位檔（.gitkeep）",
            "缺少：" + "、".join(absent) + "（版本控制時空目錄可能遺失）",
        )
    else:
        record(OK, "空目錄佔位檔（.gitkeep）", f"{len(placeholders)} 個佔位檔齊全。")

def check_docker() -> bool:
    """檢查 Docker 引擎與 compose 是否可用；回傳 Docker 是否可用。"""
    if shutil.which("docker") is None:
        record(FAIL, "Docker 引擎", "找不到 docker 指令：請安裝 Docker Desktop 並重新開啟終端機。")
        return False

    code, output = run_cmd(["docker", "info", "--format", "{{.ServerVersion}}"])
    if code != 0:
        record(
            FAIL,
            "Docker 引擎",
            "Docker 沒有在執行。請開啟 Docker Desktop，等狀態穩定後重試。"
            + (f"（訊息：{output.splitlines()[-1]}）" if output else ""),
        )
        return False
    version = output.splitlines()[-1] if output else "未知"
    record(OK, "Docker 引擎", f"運作中，Server 版本 {version}。")

    code, output = run_cmd(["docker", "compose", "version"])
    if code != 0:
        record(FAIL, "Docker Compose", "找不到 `docker compose`，請更新 Docker Desktop 至含 Compose V2 的版本。")
    else:
        record(OK, "Docker Compose", output.splitlines()[0] if output else "可用。")
    return True


def check_containers() -> None:
    """檢查容器目前執行狀態（唯讀）。"""
    code, output = run_cmd(["docker", "compose", "ps", "--format", "json"], timeout=40)
    if code != 0:
        record(WARN, "容器狀態", "查不到容器狀態（可能尚未啟動過）；可先執行 `docker compose up -d`。")
        return

    entries = []
    for line in output.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue

    if not entries:
        record(WARN, "容器狀態", "目前沒有任何容器；首次啟動請執行 `docker compose up -d --build`。")
        return

    running = [str(e.get("Service") or e.get("Name")) for e in entries if (e.get("State") or "").lower() == "running"]
    stopped = [str(e.get("Service") or e.get("Name")) for e in entries if (e.get("State") or "").lower() != "running"]
    if stopped:
        record(
            WARN,
            "容器狀態",
            f"執行中 {len(running)} 個（{', '.join(running) or '無'}）；未執行：{'、'.join(stopped)}（若僅測 API 可忽略其他服務）。",
        )
    else:
        record(OK, "容器狀態", f"全部 {len(running)} 個服務執行中：{'、'.join(running)}。")


def check_project_map() -> None:
    """執行 PROJECT_MAP.md 一致性檢查器。"""
    checker = ROOT / "scripts" / "check_project_map.py"
    if not checker.is_file():
        record(FAIL, "PROJECT_MAP 一致性", "找不到 scripts/check_project_map.py。")
        return
    code, output = run_cmd([sys.executable, str(checker)], timeout=60)
    if code == 0:
        record(OK, "PROJECT_MAP 一致性", "索引與實際結構一致。")
    else:
        tail = " / ".join(output.splitlines()[-4:]) if output else "無輸出"
        record(FAIL, "PROJECT_MAP 一致性", f"檢查未通過：{tail}")


def main() -> int:
    from datetime import datetime
    print("=" * 68)
    print(f"local-ai-agent 啟動前一鍵體檢（Preflight Check） [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
    print(f"專案根目錄：{ROOT}")
    print("=" * 68)

    env = check_env_file()
    if env:
        check_model(env)
        check_search_policy(env)
        check_context(env)
        check_temperature(env)
    else:
        record(WARN, "模型與連網設定", "因為沒有 .env，略過模型、連網政策與推論參數檢查。")

    check_paths()
    docker_ready = check_docker()
    if docker_ready:
        check_containers()
    else:
        record(WARN, "容器狀態", "Docker 尚未就緒，略過容器檢查。")
    check_project_map()

    print()
    for level, title, detail in results:
        print(f"[{level}] {title}")
        if detail:
            print(f"        {detail}")

    fails = [r for r in results if r[0] == FAIL]
    warns = [r for r in results if r[0] == WARN]
    print()
    print("-" * 68)
    if fails:
        print(f"結論：尚有 {len(fails)} 項紅燈、{len(warns)} 項黃燈。請先處理紅燈項目再啟動。")
        print("提示：完整除錯步驟見 USER_GUIDE.md 第 8 章。")
        return 1
    if warns:
        print(f"結論：全部必要項目通過，另有 {len(warns)} 項黃燈提醒（可啟動，但建議看一下）。")
        print("下一步（全開）：docker compose up -d --build")
        print("下一步（省記憶體僅開核心）：docker compose up -d --build orchestrator ollama")
        return 0
    print("結論：全部綠燈通過，可以啟動：docker compose up -d --build")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    except Exception:
        pass
    sys.exit(main())
