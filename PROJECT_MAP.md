# PROJECT_MAP｜local-ai-agent 專案結構索引

> **核心維護規範**：任何程式碼專案的建立、修改或維護工作，都必須先讀取專案根目錄的 `PROJECT_MAP.md`。每當新增、移動、刪除或改變核心檔案職責時，必須在同一工作流程中同步更新索引並驗證一致性；不得把索引當成檔案權限或安全邊界。

## /（根目錄）
- `PROJECT_MAP.md`：專案結構索引（本檔案）；核心職責變動時須同步更新並驗證一致性。
- `README.md`：使用者操作手冊（八大章節：系統總覽、啟停、互動入口、記憶管理、法庭、提案審批、離線／受控連網切換、疑難排解）。
- `.env`：環境設定——主力模型、WEB_SEARCH_MODE、HUMAN_PRESENCE、受控頻率限流、n8n/postgres 連線設定（零外部 API-Key）。
- `.env.example`：非機密環境設定範本（不含任何 API-Key 或秘密），供複製為 `.env`。
- `.gitignore`：Git 忽略規則——排除 `.env`、秘密、模型權重、快取與執行期產物。
- `docker-compose.yml`：Docker Compose 部署——ollama / open-webui / orchestrator / research-gateway / postgres / n8n 六服務；private_brain 內網拆分，僅 research-gateway 對外擷取。

## archive/
- `archive/`：歷史記憶歸檔區，存放已淘汰或過時的核心記憶副本。
- `archive/memory/`：長期記憶歸檔存放點（結構資料夾，目前空）。

## debate/
- `debate/`：五人法庭辯論輸出與執行摘要區。
- `debate/runs/`：法庭執行摘要（case_record）保存目錄；save_run 產出處（含 .gitkeep 佔位）。

## memory/
- `memory/`：長期外部記憶庫（Markdown 記憶檔）；AI 可 Append，核心禁改。
- `memory/knowledge.md`：長期知識記憶，記錄經驗與知識點。
- `memory/projects.md`：專案狀態記憶，記錄專案進度與環境。
- `memory/reflections.md`：反省紀錄，記錄反思與改進。
- `memory/rules.md`：規則記憶，記錄適用規則與情景。
- `memory/scratchpad.md`：短期工作筆記與待處理事項（允許 AI Append）。
- `memory/constitution.md`：核心憲法摘要（種子檔）——強制繁體中文、防思考迴圈、不可擅自修改核心原則；僅摘要，權威來源為 `system/`。
- `memory/state_snapshot.md`：系統狀態快照範本（環境、模型、連網政策、記憶、提案與案件的快照格式與還原方式）。
- `memory/.gitkeep`：目錄佔位檔，確保空目錄可被版本控制保留。

## orchestrator/
- `orchestrator/`：本地 Orchestrator（Python 僅 stdlib），Layer 2-5 核心邏輯。
- `orchestrator/config.py`：環境設定集中讀取；遵守本地研究（零 API-Key）政策。
- `orchestrator/router.py`：任務分類（DIRECT/COURT/NEEDS_INFO）與搜尋觸發判定。
- `orchestrator/ollama_client.py`：呼叫本地 Ollama 推理（Layer 1）。
- `orchestrator/personas.py`：載入五角色提示詞（advocate/critic/cross_examiner/summarizer/judge）。
- `orchestrator/memory.py`：長期記憶 Append 操作（初始順序 bug 已修）。
- `orchestrator/privacy_filter.py`：資料最小化／敏感性資訊剝離與搜尋 query 構建。
- `orchestrator/gateway_client.py`：ResearchClient——呼叫本地 Research Gateway（query + 授權 URL + authorized 標記）。
- `orchestrator/court.py`：CourtDecorator——五人法庭辯論流程（唯一 case_id、最多兩輪、REASONING SATURATED 標記）+ save_run。
- `orchestrator/reflection.py`：Reflection Engine，執行後自我反省（只記錄可觀察結果）。
- `orchestrator/proposals.py`：提案審批流程（Human Approval gate；唯一 PROP 編號，只寫 pending/）。
- `orchestrator/orchestrator.py`：主邏輯；Router→_research（人授權 URL）→DIRECT/COURT→Reflection。
- `orchestrator/serve.py`：HTTP 端點啟動服務（端口 8091）。
- `orchestrator/Dockerfile`：Orchestrator 容器映像（無第三方依賴）。
- `orchestrator/requirements.txt`：本模組依賴清單（stdlib，無第三方）。

## proposals/
- `proposals/`：提案審批區（另類、審批管理）。
- `proposals/approval_queue.md`：提案審批序列，記錄待審提案。
- `proposals/approved/`：已核准提案存放（結構資料夾，含 .gitkeep 佔位）。
- `proposals/pending/`：待審提案存放（結構資料夾，含 .gitkeep 佔位）。
- `proposals/rejected/`：已駁回提案存放（結構資料夾，含 .gitkeep 佔位）。

## scripts/
- `scripts/`：本地輔助管理及驗證工具；只放可重用腳本，不得放測試檔。
- `scripts/check_project_map.py`：PROJECT_MAP.md 一致性檢查器——驗證索引路徑存在及第一方檔案覆蓋率（`python scripts/check_project_map.py`）。
- `scripts/preflight_check.py`：啟動前一鍵體檢——檢查 .env 是否存在與 OLLAMA_MAIN_MODEL 是否已填、WEB_SEARCH_MODE 與 HUMAN_PRESENCE 雙閘門、OLLAMA_CTX 建議範圍、關鍵檔案與 .gitkeep 佔位、Docker 引擎與 Compose、容器狀態、PROJECT_MAP 一致性；以綠燈／黃燈／紅燈白話輸出（python scripts/preflight_check.py）。

## system/
- `system/`：核心設定與規則（唯讀、AI 不可修改）。
- `system/system_prompt.md`：系統主提示詞，定義全系統身份與規範。
- `system/identity.md`：系統身份與能力（含本地瀏覽器擷取、零 API-Key）。
- `system/core_rules.md`：027 條核心規則（含本地擷取政策 RULE_022-027）。
- `system/security_rules.md`：安全規則（唯讀、不得間接覆蓋受保護檔案）。
- `system/personas/`：五人法庭角色提示詞目錄。
- `system/personas/advocate.md`：正方提倡者角色提示詞。
- `system/personas/critic.md`：反方批判者角色提示詞。
- `system/personas/cross_examiner.md`：交叉詢問者角色提示詞。
- `system/personas/summarizer.md`：總結者角色提示詞。
- `system/personas/judge.md`：法官角色提示詞（判決／置信度／human approval）。

## temp/
- `temp/`：規格、實作日誌與臨時產物目錄。
- `temp/local_ai_self_evolving_agent.md`：原始完整技術規格文件。
- `temp/todo-list.md`：零基礎保姆級人類待辦清單（階段一至六：環境安裝、`.env`、容器與模型、記憶／法庭／審批／索引、n8n、免 API-Key 受控擷取）。
- `temp/test.prompt`：可直接貼給 AI 執行的全自動啟動與端對端驗收測試指令（Boot 健康檢查、Layer 1／3.5／4 三題分級 Smoke Test、報告與索引同步規範）。
- `temp/scan.prompt`：唯讀磁碟空間濃縮掃描指令（Top 20 瘦身目標與風險分級）。
- `temp/clean.prompt`：嚴格白名單低風險快取清理指令（靜默執行、結算表回報）。

## web/
- `web/`：網絡擷取政策、快取與 logs 目錄。
- `web/search_policy.md`：Local Research Policy——授權閘門、真人監看、受控頻率、禁止 Google 自動化（零 API-Key）。
- `web/cache/`：Research Gateway 擷取暫存目錄（結構資料夾，含 .gitkeep 佔位）。
- `web/logs/`：擷取／系統日誌存放（結構資料夾，含 .gitkeep 佔位）。

## web-gateway/
- `web-gateway/`：本地 Human-Supervised Research Gateway（Layer 6 / 零 API-Key / Playwright）。
- `web-gateway/gateway.py`：LocalResearchGateway——Web 授權閘門（OFF/HUMAN_PRESENCE）、受控頻率限流、有限重試、Playwright 擷取授權 URL、來源 metadata 與 /health 檢查。
- `web-gateway/Dockerfile`：Gateway 容器映像（僅 playwright 依賴）。
- `web-gateway/requirements.txt`：本模組依賴清單（playwright）。

## workflows/
- `workflows/`：可直接匯入本地 n8n 的工作流模板目錄（僅 HTTP 節點串接，不含任何憑證）。
- `workflows/local_ai_agent_router_court.json`：n8n 工作流模板——手動觸發 → 設定任務內容 → 呼叫總機 /process → 依 route 分流；COURT 走「法庭結果摘要（待人工審核）」，其餘走「直接回答或需要補資料」。
