"""router.py — 任務分類與風險評估（第 9.3 節）。

分類結果只可為 DIRECT / COURT / NEEDS_INFO。不得為節省 Token 錯誤降級 DIRECT。
另判斷是否需要即時／外部資訊（第 9.10 節搜尋觸發條件）。
註：關鍵字清單同時保留繁簡體字樣，僅用於比對使用者多元輸入，非系統文件用語。
"""
import re

_HIGH_IMPACT = [
    "docker", "docker compose", "體積", "体积", "volume", "刪除", "删除",
    "覆蓋", "覆盖", "重建", "權限", "权限", "安全", "api key", "network",
    "網絡", "網路", "外部", "migrate", "migration", "部署", "database",
    "schema", "正式環境", "正式环境", "破壞", "破坏", "password", "憑證", "证书", "sqlite", "vector", "rag"
]

_COMPLEX = [
    "架構", "架构", "選型", "选型", "選擇", "选择", "取捨", "取舍",
    "方案", "設計", "设计", "不確定性", "不确定性", "高影響", "高影响",
    "法庭", "辯論", "辩论", "利弊", "改善提案", "評估", "评估", "風險", "风险", "替代方案"
]

_TIME_SENSITIVE = [
    "最新", "recent", "2026", "版本", "price", "價格", "价格",
    "政策", "法規", "法规", "新聞", "新闻", "時事", "state",
    "api 更新", "官方文件",
]


class Router:
    KB_SEARCH_MODES = {"ASK", "AUTO_AFTER_OPT_IN"}

    def classify(self, task: str) -> str:
        task_lower = task.lower()
        # 若使用者已明確要求啟動法庭辯論，直接進入 COURT，不被 NEEDS_INFO 攔截
        if any(k in task_lower for k in ["法庭", "辯論", "辩论"]):
            return "COURT"
        if self._needs_info(task_lower):
            return "NEEDS_INFO"
        if self._is_court(task_lower):
            return "COURT"
        return "DIRECT"

    def _needs_info(self, task: str) -> bool:
        # 缺少硬性資料（硬體／版本／數據）會改變結論 → 先詢問，不可自行補假設
        markers = r"(硬體|硬件|gpu|vram|ram|cpu|作業系統|版本|預算|資料量)"
        intent = r"([?？]|嗎|几|幾|多少|應選|應該選|建議|該用|要選)"
        # 若問題中已提供具體規格數字（如 12gb、16g、rtx 4060），視為條件已給足，不重複追問
        has_concrete_spec = bool(re.search(r"(\d+\s*(gb|g|tb|t|mb|b)|rtx|gtx|m1|m2|m3|m4)", task))
        if has_concrete_spec:
            return False
        return bool(re.search(markers, task) and re.search(intent, task))

    def _is_court(self, task: str) -> bool:
        for kw in _HIGH_IMPACT + _COMPLEX:
            if kw in task:
                return True
        return False

    def needs_search(self, task: str, mode: str) -> bool:
        # 搜尋授權閘門：mode 不屬於授權模式 → 不觸發搜尋
        if mode not in self.KB_SEARCH_MODES:
            return False
        full = task.lower()
        if any(keyword in full for keyword in ["搜尋", "google", "搜索", "來源", "上網", "最新資料", "查證"]):
            return True
        if any(keyword in full for keyword in _TIME_SENSITIVE):
            return True
        return False
