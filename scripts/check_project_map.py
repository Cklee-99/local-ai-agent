"""check_project_map.py — PROJECT_MAP.md 一致性檢查器（第 3 節 / 第 15.2 節）。

用途：
1. 檢查索引內每個路徑確實存在。
2. 檢查所有第一方程式碼、設定、文件及資料夾均已被索引覆蓋。
3. 不修改任何檔案；僅輸出結果與結束碼（0 = 通過，1 = 有落差）。

用法：
    python scripts/check_project_map.py
"""
import os
import re
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(ROOT, "PROJECT_MAP.md")

# 不逐一索引的生成／依賴／暫存目錄
EXCLUDED_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build",
    ".idea", ".vscode", "ollama_models", "temp",
}
# 執行期產物或本機測試暫存檔：只索引所屬資料夾，不逐一列出
EXCLUDED_FILES = {"capture_placeholder", "test_req.json"}
INDEXED_EXTENSIONS = (".py", ".md", ".yml", ".yaml", ".txt", ".json", ".sh")
INDEXED_NAMES = {"Dockerfile", ".env", ".env.example", ".gitignore", "PROJECT_MAP.md"}


def _log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


def parse_map():
    """取出索引內所有反引號包住的路徑（忽略目錄結尾斜線與佔位符）。"""
    paths = set()
    with open(MAP_PATH, "r", encoding="utf-8") as fh:
        for line in fh:
            if not line.lstrip().startswith("- "):
                continue
            for token in re.findall(r"`([^`]+)`", line):
                token = token.strip().rstrip("/")
                if not token or token.startswith(("http", "<", "python ")):
                    continue
                if any(ch in token for ch in "*?<>|"):
                    continue
                paths.add(token.replace("\\", "/"))
    return paths


def walk_first_party():
    """回傳應納入索引的資料夾與核心檔案（相對路徑）。"""
    dirs, files = set(), set()
    # 動態執行期目錄：只索引資料夾本身，不逐一檢查裡面生成的報告或快取檔案
    runtime_artifact_dirs = {
        "debate/runs",
        "proposals/pending",
        "proposals/approved",
        "proposals/rejected",
        "web/cache",
        "web/logs",
    }
    for current, subdirs, filenames in os.walk(ROOT):
        subdirs[:] = [d for d in subdirs if d not in EXCLUDED_DIRS]
        rel_dir = os.path.relpath(current, ROOT).replace("\\", "/")
        if rel_dir != ".":
            dirs.add(rel_dir)
        # 若為動態執行期目錄，跳過內部檔案檢查（僅保留目錄本身）
        if rel_dir in runtime_artifact_dirs:
            continue
        for name in filenames:
            if name in EXCLUDED_FILES or name.endswith(".pyc"):
                continue
            rel_file = name if rel_dir == "." else f"{rel_dir}/{name}"
            if name in INDEXED_NAMES or name.endswith(INDEXED_EXTENSIONS):
                files.add(rel_file)
    return dirs, files


def main() -> int:
    if not os.path.exists(MAP_PATH):
        _log("FAIL: 根目錄缺少 PROJECT_MAP.md")
        return 1

    indexed = parse_map()
    dirs, files = walk_first_party()
    expected = dirs | files

    missing_on_disk = sorted(p for p in indexed if not os.path.exists(os.path.join(ROOT, p)))
    not_indexed = sorted(expected - indexed)

    _log(f"索引條目: {len(indexed)} / 實際第一方路徑: {len(expected)}")
    if missing_on_disk:
        _log("FAIL: 索引列出但實際不存在：")
        for path in missing_on_disk:
            print(f"  - {path}")
    if not_indexed:
        _log("FAIL: 存在但未被索引：")
        for path in not_indexed:
            print(f"  - {path}")
    if missing_on_disk or not_indexed:
        return 1

    _log("PASS: PROJECT_MAP.md 與實際結構一致")
    return 0


if __name__ == "__main__":
    sys.exit(main())
