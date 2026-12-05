# local-ai-agent 使用者操作手冊（USER_GUIDE）

> 本手冊寫給「剛把系統裝好、但還不熟 Docker 與 AI 流程」的使用者。
> 所有指令、連接埠與檔案路徑**都對應本專案實際程式碼**（`docker-compose.yml`、`orchestrator/`、`web-gateway/`、`memory/`、`proposals/`、`debate/`）。
> 若程式碼有變動，請以 `PROJECT_MAP.md` 為索引重新核對。

---

## 目錄

1. 系統總覽與核心設計理念（白話版）
2. 日常啟動與關閉流程
3. 三種主要互動方式
4. 如何閱讀與管理 Markdown 長期記憶（Layer 2）
5. 如何觸發與檢視五人法庭辯論（Layer 3.5）
6. 如何審批 AI 的自我演化提案（Layer 4）
7. 如何切換純離線模式與受控連網搜尋（Layer 6）
8. 常見問題與防呆急救箱（Troubleshooting）
- 附錄 A：常用指令速查表
- 附錄 B：絕對不能做的事（安全紅線）

---

## 1. 系統總覽與核心設計理念（白話版）

### 1-1 這套系統是什麼？

一句話：**一套完全跑在你這台電腦上、不用註冊帳號、不用付費、不用任何雲端 API-Key 的「AI 助理 + 內部會議室 + 提案審核流程」**。

它由六個 Docker 容器組成（定義在 `docker-compose.yml`）：

| 容器名稱 | 對外連接埠 | 白話用途 |
| --- | --- | --- |
| `local-ai-ollama` | `11434` | **AI 的大腦**（真正做推理的模型跑在這裡） |
| `local-ai-open-webui` | `8080` | **聊天視窗**（像 ChatGPT 的網頁介面，直接跟大腦對話） |
| `local-ai-orchestrator` | `8091` | **總機與會議主席**（Router 分流、法庭辯論、反思、記憶寫入） |
| `local-ai-research-gateway` | `8090` | **受控上網窗口**（只有你要它去讀某個網址時才會動作） |
| `local-ai-postgres` | 不對外 | n8n 的資料庫 |
| `local-ai-n8n` | `5678` | **自動化排程工具**（可選，用 HTTP 節點呼叫總機） |

### 1-2 你送出一個問題之後，系統怎麼跑？

```text
你（Open WebUI / 終端機 / n8n）
        │
        ▼
Orchestrator 總機（orchestrator/orchestrator.py）
        │
        ├─ Router 分流（orchestrator/router.py）
        │     ├─ DIRECT      → 直接回答（單次推理，快）
        │     ├─ COURT       → 五人法庭辯論（慢，但會多角度檢查）
        │     └─ NEEDS_INFO  → 先反問你缺哪些關鍵資料（不亂猜）
        │
        ├─（可選）Research Gateway 受控擷取你授權的網址（Layer 6）
        │
        ├─ DIRECT → orchestrator/ollama_client.py 呼叫 Ollama 回答
        ├─ COURT  → orchestrator/court.py 依序請五位角色發言 → 判決
        │             └─ 案件紀錄寫入 debate/runs/CASE-YYYYMMDD-HHMMSS.md
        │
        └─ Reflection 反思（orchestrator/reflection.py）
              └─ 追加一筆紀錄到 memory/reflections.md
                    └─（若值得改進）建立提案 → proposals/pending/PROP-YYYYMMDD-NNN.md
                          └─ 等你人工批准，AI 不會自己改規則
```

### 1-3 五個原則是這套系統的靈魂

1. **零 API-Key**：`.env` 裡沒有任何雲端金鑰；模型推理全在本機。
2. **單一模型底座**：五位法庭角色是**同一個模型**輪流扮演，依序呼叫，不會同時佔滿顯示卡記憶體。
3. **人類是最後批准者**：AI 可以提改善提案，但**不能**自己改核心規則、身分或安全規則。
4. **思考與記憶隔離**：只保存「可檢查的觀察與結論」，不保存模型的隱藏逐步思考。
5. **索引即地圖**：`PROJECT_MAP.md` 是專案唯一索引，任何檔案增減都要同步更新並驗證。

---

## 2. 日常啟動與關閉流程

> 以下指令都必須在**專案根目錄**（也就是 `docker-compose.yml` 所在的那一層）執行。
> Windows 使用者請開 **PowerShell**；若用 Git Bash，把 `curl.exe` 改成 `curl` 即可。

### 2-1 開機：每天第一次使用

**步驟 1：啟動 Docker Desktop**
工作列鯨魚圖示變綠色才算就緒（這是 Docker 引擎，不是本專案的一部分）。

**步驟 2：一鍵體檢（推薦，30 秒）**
```powershell
python scripts\preflight_check.py
```
它會逐項用白話告訴你 `[綠燈]`／`[黃燈]`／`[紅燈]`：`.env` 是否存在、`OLLAMA_MAIN_MODEL` 是否已填、連網政策是否安全、Docker 是否在跑、容器與索引是否就緒。
- 看到「結論：全部綠燈通過」→ 直接往下做。
- 看到紅燈 → 先照它給的提示處理（或看第 8 章），**不要**硬啟動。
- 此腳本完全唯讀，不會改你的 `.env`、不會啟動容器、不會動記憶檔。

**步驟 3：啟動六個容器**
```powershell
docker compose up -d
```
- 第一次或程式碼有改動時，加上建置參數：
```powershell
docker compose up -d --build
```
- `-d` 代表「在背景執行」，不會卡住你的終端機。

**步驟 4：確認容器都活著**
```powershell
docker compose ps
```
預期看到 6 個服務、`STATUS` 為 `Up`：

```text
local-ai-ollama            Up   0.0.0.0:11434->11434/tcp
local-ai-open-webui        Up   0.0.0.0:8080->8080/tcp
local-ai-orchestrator      Up   0.0.0.0:8091->8091/tcp
local-ai-research-gateway  Up   0.0.0.0:8090->8090/tcp
local-ai-postgres          Up   5432/tcp
local-ai-n8n               Up   0.0.0.0:5678->5678/tcp
```
> `n8n` 首次啟動較慢（30–60 秒），其餘五個若已 `Up` 就可以先開始使用。

**步驟 5：確認「大腦」裡真的有模型**
```powershell
docker compose exec ollama ollama list
```
- 清單必須包含你在 `.env` 的 `OLLAMA_MAIN_MODEL` 指定的模型名稱。
- 若清單是空的或名稱不符，見第 8 章「`[NO_MODEL]`」處理方式。

**步驟 6：三個健康檢查（各一行，很快）**
```powershell
curl.exe -s http://localhost:8090/health
curl.exe -s http://localhost:11434/api/ps
curl.exe -s -o NUL -w "orchestrator_http=%{http_code}`n" http://localhost:8091/process
```
- Gateway 應回 `{"status": "OK", "mode": "OFF", "human_presence": false, ...}`。
- `/api/ps` 回傳目前載入的模型（尚未推理時可能為空清單，正常）。
- Orchestrator 對 `GET` 會回 `501`（它只接受 `POST /process`），**只要不是「連線失敗」就代表服務活著**。

**步驟 7：打開聊天視窗**
瀏覽器開啟 <http://localhost:8080> → 左上角模型下拉選單選你的模型 → 開始對話。
（首次使用需建立本地管理員帳號；Email 可以填 `admin@local.test` 這類假信箱，不會寄信。）

### 2-2 關機：釋放記憶體與顯示卡

**情境 A：只是今天不用了（推薦）**
```powershell
docker compose stop
```
- 容器停止但不會被刪除，資料（模型、聊天紀錄、記憶檔）都留著；下次 `docker compose up -d` 幾秒就回來。

**情境 B：要關掉 Docker Desktop 本體**
先執行 `docker compose stop`，再從工作列右鍵 Docker Desktop → **Quit Docker Desktop**。

**情境 C：要完全離線（拔網路線測試）**
容器照常跑即可；本系統預設 `WEB_SEARCH_MODE=OFF`，斷網不影響推理。

> **不要**隨便使用 `docker compose down -v`：`-v` 會刪除 Volume，等於把模型、Open WebUI 帳號與聊天紀錄全部清空。

---

## 3. 三種主要互動方式（我該去哪裡跟 AI 說話？）

先講最重要的一件事，避免你之後困惑：

| 入口 | 會不會經過 Router／法庭 | 適合做什麼 |
| --- | --- | --- |
| **Open WebUI**（`http://localhost:8080`） | **不會**（`docker-compose.yml` 讓它直連 `http://ollama:11434`） | 純聊天、寫文章、翻譯、問答 |
| **Orchestrator `/process`**（`http://localhost:8091/process`） | **會**（Router → DIRECT／COURT／NEEDS_INFO → 反思） | 需要分流、法庭、記憶與反思的正式任務 |
| **終端機 CLI**（容器內 `python -m orchestrator.orchestrator`） | **會**（同一套 `Orchestrator.process()`） | 不想開瀏覽器、要快速看 JSON 結果 |
| **n8n**（`http://localhost:5678`） | **會**（用 HTTP 節點打 `/process`） | 定時排程、自動化 |

### 3-1 方式一：Open WebUI 網頁聊天（最簡單）

1. 瀏覽器開 <http://localhost:8080>。
2. 上方模型下拉選單選 `OLLAMA_MAIN_MODEL` 指定的模型。
3. 直接輸入問題，例如：`請用繁體中文解釋什麼是容器化。`

**注意**：這條路是「你 ↔ 模型」直連，**不會**觸發五人法庭，也**不會**寫入 `memory/reflections.md`。
若你要驗證法庭或反思，請改用 3-2 或 3-3。

### 3-2 方式二：呼叫 Orchestrator 的 `/process`（完整流程）

**PowerShell 範例（簡單任務，預期走 DIRECT）**：
```powershell
$json = @{ task = "把『Hello World』翻譯成繁體中文。"; goal = "日常翻譯"; extra_info = "" } | ConvertTo-Json
$res = Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 900
$res.route
$res.answer
$res.reflection
```
- **一定要用 `[Text.Encoding]::UTF8.GetBytes($json)`**：Windows PowerShell 5.1 直接送中文字串會亂碼。
- 回傳欄位：`route`、`task`、`answer`、`research`、`reflection`；若走法庭另有 `case_id`、`verdict`、`case_record`、`run_path`。

**curl 版本（Git Bash／命令提示字元）**：
```bash
curl -s -X POST http://localhost:8091/process \
  -H "Content-Type: application/json" \
  -d '{"task":"把 Hello World 翻譯成繁體中文","goal":"日常翻譯","extra_info":""}'
```

**若 Router 回 `NEEDS_INFO`**：代表它認為缺少會改變結論的關鍵資料（例如沒說硬體規格、沒說版本）。補齊後重送即可，例如：
```powershell
$json = @{ task = "我的 GPU 是 RTX 4070 12GB、RAM 32GB，請建議適合的模型大小"; goal = "模型選型"; extra_info = "OS: Windows 11；Docker 28.x" } | ConvertTo-Json
```

### 3-3 方式三：終端機 CLI（在容器內執行）

本專案**不需要**在你電腦上安裝 Python 套件；直接用容器裡既有的程式：

```powershell
docker compose exec orchestrator python -m orchestrator.orchestrator "請用三句話說明這套系統的用途"
```

- 輸出是一份完整 JSON（`route`／`answer`／`reflection` 等），適合快速檢查或貼到紀錄。
- 若要帶 `goal` 與 `extra_info`，請改用 3-2 的 `/process`（CLI 只吃第一個參數作為 task）。

### 3-4 方式四：n8n 自動化（可選）

1. 瀏覽器開 <http://localhost:5678>，首次進入建立 Owner 帳號（本地假信箱即可），遇到推薦雲端功能一律選 **Skip／No**。
2. **最快的做法：直接匯入本專案附的工作流模板**
   - n8n 右上角 → **Create Workflow** → 右上角 `⋯`（或 `Ctrl + O`）→ **Import from File**
   - 選 `workflows/local_ai_agent_router_court.json`（請直接從你的電腦挑選這個檔；它不需要放進任何容器）
   - 匯入後會看到：手動觸發 → 設定任務內容 → 呼叫總機 `/process` → 是否進入五人法庭 →（COURT）法庭結果摘要（待人工審核）／（其他）直接回答或需要補資料
   - 在「設定任務內容」節點改掉 `task`、`goal`、`extra_info` 三個值，按 **Execute Workflow** 即可。
3. **或自己手動建立**（想理解每個欄位時）：
   - `Manual Trigger`（手動測試）或 `Schedule Trigger`（定時）
   - `HTTP Request`：
     - Method：`POST`
     - URL：`http://orchestrator:8091/process`（**在 n8n 容器內請用服務名稱 `orchestrator`，不要用 `localhost`**）
     - Body Content Type：`JSON`
     - Body：`{"task":"整理今日 scratchpad 待辦","goal":"每日摘要","extra_info":""}`
   - `IF` 節點判斷 `{{ $json.route }}` 是否等於 `COURT`，分流檢視判決或直接答案。
4. 按 **Save** → **Execute Workflow**，看到綠色勾勾與 Orchestrator 回傳 JSON 即成功。

> 模板只是「呼叫既有入口」的殼，**不含任何憑證**，也不會自動核准提案或修改記憶。
> n8n 只在 `private_brain` 內網，**不要**把它接到對外網路，也不要掛載 `memory/`、`system/`。

### 3-5 直接跟 Ollama 說話（除錯用）

```powershell
docker compose exec ollama ollama run <你的模型名稱> "請用繁體中文自我介紹"
```
或從主機打 API：
```powershell
$body = @{ model = "<你的模型名稱>"; prompt = "請用繁體中文自我介紹"; stream = $false } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:11434/api/generate -Method Post -ContentType "application/json" -Body ([Text.Encoding]::UTF8.GetBytes($body))
```
這條路完全繞過 Router，用來確認「模型本身有沒有問題」最快。

---

## 4. 如何閱讀與管理 Markdown 長期記憶（Layer 2）

### 4-1 記憶檔案在哪裡、各記什麼

全部在專案根目錄的 `memory/` 資料夾（容器內對應 `/app/memory`，且是**直接掛載你的本機資料夾**，所以你在電腦上改，容器立刻看到）：

| 檔案 | 內容 | 誰可以寫 |
| --- | --- | --- |
| `memory/knowledge.md` | 已驗證的知識條目（要附來源） | **只有你**（AI 只讀，可提提案） |
| `memory/projects.md` | 專案狀態、已確認決策、待確認事項 | **只有你**（AI 只讀，可提提案） |
| `memory/rules.md` | 已批准的非核心規則 | **只有你**（且只能用「追加」方式，禁止整份重寫） |
| `memory/reflections.md` | 每次任務後的反思紀錄 | **AI 可自動 Append**（`orchestrator/memory.py` 白名單） |
| `memory/scratchpad.md` | 短期工作筆記、待辦 | **AI 可自動 Append**，你也可以直接編輯 |

> 程式層面的硬限制：`orchestrator/memory.py` 的 `append()` 只允許寫入 `reflections.md` 與 `scratchpad.md`，其他三個檔案就算 AI 想寫也會被拒絕。這是設計，不是 bug。

### 4-2 怎麼打開與編輯

**用 VS Code（推薦）**：
```powershell
code memory\projects.md
```

**用記事本**：
```powershell
notepad memory\scratchpad.md
```

編輯原則：
1. **一律存成 UTF-8**（VS Code 右下角確認編碼），否則中文會變亂碼。
2. 只「追加」內容，不要整份覆蓋既有段落（尤其是 `rules.md`）。
3. 每筆知識／規則請保留：來源、日期、信心值、驗證次數（規格第 7.3 節）。
4. **不要**把模型的隱藏逐步思考、密碼、API-Key、個資貼進記憶檔。

### 4-3 手動引導 AI 記憶的實用做法

- 想讓 AI「記得」你的環境：把硬體資訊寫進 `memory/projects.md`，例如：
  ```markdown
  ## 硬體環境（2026-11-20 確認）
  - OS: Windows 11 23H2
  - GPU: RTX 4070 / VRAM 12GB
  - RAM: 32GB
  - Docker: 28.x（WSL2 後端）
  - 主力模型: <你的模型 tag>
  ```
- 想留下「這次任務學到什麼」：直接看 `memory/reflections.md` 檔尾，那是 AI 自動追加的。
- 想指定「下次請注意」：寫進 `memory/scratchpad.md` 的 `## 待處理` 段落。

### 4-4 備份與還原（強烈建議每週一次）

**備份全部記憶到歸檔區**（`archive/memory/` 已存在，專門放歷史副本）：
```powershell
$d = Get-Date -Format "yyyyMMdd"
Copy-Item memory\*.md archive\memory\ -Force
New-Item -ItemType Directory -Force archive\memory\$d | Out-Null
Copy-Item memory\*.md archive\memory\$d\ -Force
Get-ChildItem archive\memory\$d
```

**還原某一天的版本**：
```powershell
Copy-Item archive\memory\20261120\*.md memory\ -Force
```

### 4-5 記憶什麼時候需要「壓縮」？

規格第 12 節：當記憶總量接近或超過約 **100,000 tokens** 時才需要處理。屆時流程是：
`原始記憶 → 候選摘要（提案） → 你審核 → 批准 → 原始版本先存到 archive/ → 才由你手動套用`。

**AI 不得自行摘要、覆蓋或刪除原始記憶**；你看到 AI 直接改寫 `knowledge.md` 就是違規，請用備份還原。

---

## 5. 如何觸發與檢視五人法庭辯論（Layer 3.5）

### 5-1 什麼情況會自動開庭？

分流邏輯寫在 `orchestrator/router.py`，只有兩張關鍵字清單會讓任務變成 `COURT`：

**高影響關鍵字（`_HIGH_IMPACT`）**：
`docker`、`volume`、`刪除`、`覆蓋`、`重建`、`權限`、`安全`、`api key`、`network`、`網絡`、`外部`、`migrate`、`migration`、`部署`、`database`、`schema`、`正式環境`、`破壞`、`password`、`憑證`

**複雜／取捨關鍵字（`_COMPLEX`）**：
`架構`、`選型`、`取捨`、`方案`、`設計`、`不確定性`、`高影響`、`法庭`、`辯論`
（`router.py` 內另收錄了「架構」「選型」的簡體寫法，因此兩種寫法都會命中。）

只要任務字串命中任一個（不分大小寫），就會開庭。

> 注意：`docker` 是高影響關鍵字。因此「解釋什麼是 Docker」這種看似簡單的問題**也會開庭**——這是刻意的保守設計。

### 5-2 什麼情況會先被反問（NEEDS_INFO）？

`router.py` 的 `_needs_info()` 規則是：**同時**出現「硬體關鍵字」（`硬體`／`gpu`／`vram`／`ram`／`cpu`／`作業系統`／`版本`／`預算`／`資料量`；程式另收錄「硬體」的簡體寫法）**與**「意圖字」（`?`／`？`／`嗎`／`幾`／`多少`／`應選`／`建議`／`該用`／`要選`）時，會先回 `NEEDS_INFO` 反問你。

**實務技巧**：把已知條件直接寫清楚、避免問號，就能順利進入法庭。例如：
- 會被反問：`我的電腦該選 8B 還是 14B 模型？`
- 會開庭：`我只有 12GB VRAM，請啟動法庭辯論分析 8B 與 14B 模型的利弊，並提出一項改善提案。`

### 5-3 怎麼送出一個法庭案件

```powershell
$json = @{ task = "請啟動法庭辯論，評估是否應把 WEB_SEARCH_MODE 從 OFF 改為 ASK，列出風險、替代方案與建議"; goal = "驗證法庭流程"; extra_info = "" } | ConvertTo-Json
$sw = [Diagnostics.Stopwatch]::StartNew()
$court = Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 1800
$sw.Stop()
"耗時秒數: $($sw.Elapsed.TotalSeconds)"
"route = $($court.route)"
"case_id = $($court.case_id)"
"run_path = $($court.run_path)"
```

**要有耐心**：五位角色是**依序**呼叫同一個模型（預設 1 輪、最多 2 輪），每次呼叫 HTTP 逾時上限 300 秒，整體跑數分鐘很正常。請務必加 `-TimeoutSec 1800`。

### 5-4 辯論過程與判決書在哪裡？

全部在 `debate/runs/`：

```powershell
Get-ChildItem debate\runs\*.md | Sort-Object LastWriteTime -Descending | Select-Object -First 5 Name, Length, LastWriteTime
```

檔名格式：`CASE-YYYYMMDD-HHMMSS.md`（同一天第二次以後會加 `-02`、`-03` 避免覆蓋）。

打開來看：
```powershell
code "debate\runs\$($court.case_id).md"
```

檔案結構固定為：
```text
# CASE-20261120-153000
- Model: <模型名稱>
- Rounds: 1
- Research Mode: OFF

## Court Case Record     ← 總結者整理的案件紀錄（狀態表、方案比較、爭議點、不可退讓限制、驗證計畫）
## Court Verdict          ← 法官判決（決策、支持證據、最強反駁、假設與限制、未解風險、下一步驗證、Human Approval）
```

### 5-5 五個角色分別在幹什麼？

提示詞在 `system/personas/`（**唯讀，AI 不可修改**）：

| 順序 | 角色 | 檔案 | 白話職責 |
| --- | --- | --- | --- |
| 1 | 正方論證者 | `system/personas/advocate.md` | 提出支持方案與理由 |
| 2 | 反方質疑者 | `system/personas/critic.md` | 找出風險、漏洞與反例 |
| 3 | 交叉詰問者 | `system/personas/cross_examiner.md` | 追問關鍵缺口（發現新證據時才進第二輪） |
| 4 | 總結者 | `system/personas/summarizer.md` | 產出結構化案件紀錄 |
| 5 | 判決者 | `system/personas/judge.md` | 產出判決與置信度，標示需人工批准 |

### 5-6 判決出來就能直接執行嗎？

**不行。** 判決只是「建議書」：
- 涉及修改檔案、重建 Volume、改設定等動作，**一律要你本人同意並手動執行**。
- 若案件跑到回合上限仍無新證據，系統會標記 `REASONING SATURATED`（推理已飽和），代表「再辯下去也不會有新結論」，此時看判決的「未解風險／下一步驗證」即可。
- 法庭不能凌駕安全規則與核心規則（CORE_RULE_017）。

---

## 6. 如何審批 AI 的「自我演化提案」（Layer 4 人工把關）

這是整套系統最重要的安全機制：**AI 只能提議，不能自己改規則。**

### 6-1 提案會出現在哪裡？

- 待審提案：`proposals/pending/PROP-YYYYMMDD-NNN.md`（例：`PROP-20261120-001.md`）
- 已核准：`proposals/approved/`
- 已駁回：`proposals/rejected/`
- 審批索引：`proposals/approval_queue.md`

產生提案的程式是 `orchestrator/proposals.py` 的 `create_proposal()`，它只會寫入 `pending/`，**沒有**任何自動核准的程式碼。

### 6-2 怎麼產生一筆提案（目前需手動觸發）

`/process` 主流程目前**不會**自動建立提案檔（它只會在 `memory/reflections.md` 留下反思）。若要實際產生一筆待審提案，用容器內既有模組呼叫（不是寫新程式）：

```powershell
docker compose exec -T orchestrator python -c "from orchestrator.proposals import create_proposal; print(create_proposal(target_file='memory/rules.md', reason='範例：需要一項非核心工作規則', evidence='觀察紀錄與案例', verification_count=1, expected_benefit='減少重複確認成本', risk='可能造成規則膨脹', rollback_plan='自 rules.md 移除該 RULE 區塊', suggested_change='新增 RULE 條目（僅供人工審批）', confidence=0.4))"
```

> 若 PowerShell 中文亂碼，改用 Git Bash 執行同一條指令（Python 程式碼用單引號包住）。

### 6-3 怎麼閱讀一筆提案

```powershell
Get-ChildItem proposals\pending\*.md | Sort-Object LastWriteTime -Descending
code proposals\pending\PROP-20261120-001.md
```

每份提案固定有這些欄位，**請逐項檢查**：

| 欄位 | 你要問自己的問題 |
| --- | --- |
| `Proposal ID` | 編號是否唯一、日期是否正確 |
| `Target File` | 它想改哪個檔案？是否落在「永久不可修改」範圍（`system/core_rules.md`、`system/security_rules.md`、`system/identity.md`、`system/system_prompt.md`）→ 若是，**直接駁回** |
| `Reason` | 理由合理嗎？ |
| `Evidence` | 有實際證據還是只有推測？ |
| `Verification Count` | 驗證次數是否 ≥ 3（規格第 7.4 節對「永久規則」的要求） |
| `Expected Benefit` / `Risk` | 收益與風險是否對稱 |
| `Rollback Plan` | 出事能不能撤銷 |
| `Suggested Change` | 具體要加什麼字 |
| `Confidence` | 0～1 的信心值，過低（< 0.5）建議先補證據 |
| `Status` | 應為 `WAITING HUMAN APPROVAL` |

### 6-4 批准（Approve）的完整動作

**第 1 步：把提案移到 `approved/`**
```powershell
Move-Item proposals\pending\PROP-20261120-001.md proposals\approved\ -Force
```

**第 2 步：更新審批索引 `proposals/approval_queue.md`**
在該檔「待審提案」段落下方追加一行（用 VS Code 開啟編輯）：
```markdown
- PROP-20261120-001｜Target: memory/rules.md｜核准日期: 2026-11-20｜核准人: <你的名字>
```

**第 3 步：真正套用變更（只有你本人可以做）**

若提案是「新增非核心規則」，請**追加**到 `memory/rules.md` 檔尾（禁止整份重寫）：
```markdown
## RULE-20261120-001

- Rule: <提案中的 Suggested Change 內容>
- Source: human_approved
- Verification Count: 3
- Confidence: 0.8
- Approved At: 2026-11-20
- Evidence: <提案的 Evidence 欄位內容>
```

**第 4 步：留痕與驗證**
```powershell
Copy-Item memory\rules.md archive\memory\ -Force
python scripts\check_project_map.py
```

### 6-5 駁回（Reject）的完整動作

```powershell
Move-Item proposals\pending\PROP-20261120-001.md proposals\rejected\ -Force
```
同樣在 `proposals/approval_queue.md` 追加一行紀錄（含駁回原因）。駁回後，AI **不得**自行重新提交同一提案或以其他方式繞過（規格第 10.2 節）。

### 6-6 三條鐵律

1. **沉默不算批准**：你不回覆、回「再看看」都不算核准，提案會一直躺在 `pending/`。
2. **核准只適用該提案寫明的範圍**，不能擴大解讀成「以後都可以」。
3. **AI 不得自己移動提案檔**：若你發現 `pending/` 的檔案莫名跑到 `approved/`，那是嚴重違規，請用備份還原並檢查 `temp/build_log.md` 紀錄。

---

## 7. 如何切換「純離線模式」與「受控連網搜尋」（Layer 6）

### 7-1 三種模式的差別（`.env` 的 `WEB_SEARCH_MODE`）

| 設定值 | 行為 | 適合情境 |
| --- | --- | --- |
| `OFF`（預設） | **完全不對外**，Gateway 一律回 `SEARCH_UNAVAILABLE` | 日常使用、最高隱私 |
| `ASK` | 每次需要外部資料時，先要求你提供**一個授權網址**才擷取 | 偶爾查證資料 |
| `AUTO_AFTER_OPT_IN` | 你已明確同意後，仍需你提供授權網址才會擷取 | 你已充分了解風險時 |

**兩個必須同時成立的閘門**（`web-gateway/gateway.py`）：
1. `WEB_SEARCH_MODE` 不是 `OFF`；
2. `HUMAN_PRESENCE=true`（真人正在旁邊監看）。

任何一個不成立就不會擷取。而且系統**永遠不會自己去搜尋引擎**、不會繞過驗證碼、不會抓 Google 搜尋結果頁（CORE_RULE_026）。

### 7-2 平時：維持純離線（預設就是這樣）

確認 `.env`：
```text
WEB_SEARCH_MODE=OFF
HUMAN_PRESENCE=false
```
用 VS Code 開啟：
```powershell
code .env
```
驗證 Gateway 狀態：
```powershell
curl.exe -s http://localhost:8090/health
```
預期 `"mode": "OFF"`、`"human_presence": false`。

### 7-3 需要查最新資料時：開啟受控擷取

**第 1 步：改 `.env`**
```text
WEB_SEARCH_MODE=ASK
HUMAN_PRESENCE=true
```

**第 2 步：讓容器讀到新設定（必須重建，`restart` 不會重讀 `.env`）**
```powershell
docker compose up -d orchestrator research-gateway
curl.exe -s http://localhost:8090/health
```
預期看到 `"mode": "ASK"`、`"human_presence": true`。

**第 3 步：送出任務時附上你授權的網址**

`orchestrator/orchestrator.py` 會從 `extra_info` 擷取 `source_url=...`：
```powershell
$json = @{ task = "請查證這個頁面的內容並整理重點，並標示來源與擷取時間"; goal = "查證資料"; extra_info = "source_url=https://example.com/some-page" } | ConvertTo-Json
$res = Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($json)) -TimeoutSec 900
$res.research.status
$res.research.source_url
```

**第 4 步（可選）：直接測試 Gateway 擷取**
```powershell
$body = @{ query = "頁面重點"; url = "https://example.com/some-page"; authorized = $true } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8090/search -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($body)) -TimeoutSec 120
```
- 成功回 `"status": "OK"`，並包含 `source_url`、`source_title`、`source_published`、`captured_text`、`retrieved_at`、`screenshot`。
- 擷取暫存與截圖存在 `web/cache/`（容器內 `/app/web/cache`）。

**第 5 步：受控頻率限制（不要亂調）**

`.env` 內的保護值：
```text
WEB_SEARCH_MAX_REQUESTS_PER_MINUTE=1
WEB_SEARCH_MAX_CONCURRENCY=1
WEB_SEARCH_TIMEOUT_SECONDS=45
WEB_SEARCH_MAX_RETRIES=1
WEB_SEARCH_CACHE_TTL_HOURS=24
```
每分鐘最多 1 次請求、同一網址 24 小時內會用快取。這是為了避免變成「自動爬蟲」，請保持保守。

### 7-4 用完之後：切回離線

```text
WEB_SEARCH_MODE=OFF
HUMAN_PRESENCE=false
```
```powershell
docker compose up -d orchestrator research-gateway
curl.exe -s http://localhost:8090/health
```
確認 `"mode": "OFF"` 後再繼續日常使用。

### 7-5 隱私檢查清單

- [ ] `.env`、`memory/`、`system/` 內**沒有任何**雲端 API-Key。
- [ ] `WEB_SEARCH_MODE=OFF` 時，Gateway 確實回 `SEARCH_UNAVAILABLE`。
- [ ] 擷取時只傳「目標網址 + 去敏後的最短查詢字串」（`orchestrator/privacy_filter.py` 會自動遮蔽 email、電話、疑似金鑰）。
- [ ] 外部擷取結果**不會**自動寫進 `memory/knowledge.md`（只作為該次任務的暫時上下文）。

---

## 8. 常見問題與防呆急救箱（Troubleshooting）

> 通用除錯三步驟：**① 看容器狀態 → ② 看日誌 → ③ 縮小問題範圍**。
> 看日誌（按 `Ctrl + C` 結束追蹤）：
> ```powershell
> docker compose logs --tail=50 orchestrator
> docker compose logs -f orchestrator
> ```

### 8-1 回應出現 `[NO_MODEL] OLLAMA_MAIN_MODEL 未設定`

**原因**：`.env` 的 `OLLAMA_MAIN_MODEL` 是空的（目前專案預設就是空值）。

**處理**：
1. 先確認硬體（規格第 16 節要求，不可跳過）：GPU 型號、VRAM、RAM、磁碟空間。
2. 編輯 `.env`：
   ```text
   OLLAMA_MAIN_MODEL=<你要用的模型 tag，例如 qwen2.5:7b-instruct>
   ```
3. 下載模型（名稱要與上面完全一致）：
   ```powershell
   docker compose exec ollama ollama pull <模型 tag>
   docker compose exec ollama ollama list
   ```
4. 重建 Orchestrator 讓它讀到新環境變數：
   ```powershell
   docker compose up -d orchestrator
   ```
5. 重新送出一次任務驗證。

### 8-2 回應出現 `[OLLAMA_ERROR] ...`

**原因**：Orchestrator 連不到 Ollama，或模型名稱不存在。

**處理**：
```powershell
docker compose ps ollama
docker compose exec orchestrator python -c "from orchestrator.config import ollama_base_url, main_model; print(ollama_base_url(), main_model())"
curl.exe -s http://localhost:11434/api/tags
```
- `ollama_base_url()` 在容器內應為 `http://ollama:11434`。
- `/api/tags` 清單若沒有 `main_model()` 印出的名稱 → 重新 `pull` 或修正 `.env`。

### 8-3 思考很久、甚至像在鬼打牆（無限迴圈）

**判斷**：
```powershell
curl.exe -s http://localhost:11434/api/ps
docker compose logs --tail=30 orchestrator
```

**處理順序（由溫和到積極）**：
1. **縮小任務**：把「一次做完五件事」拆成五個問題，通常立刻改善。
2. **確認停止條件**：法庭最多 2 輪，若案件紀錄出現 `REASONING SATURATED`，代表推理已飽和，直接看判決的「未解風險／下一步驗證」即可。
3. **調整推論參數**（`.env`，改完要 `docker compose up -d orchestrator`）：
   ```text
   OLLAMA_CTX=8192
   OLLAMA_TEMPERATURE=0.6
   OLLAMA_REPEAT_PENALTY=1.12
   ```
   規格第 14 節建議範圍：`num_ctx` 8192–16384、`repeat_penalty` 1.15–1.25、`temperature` 0.6–0.8。**不要**只靠調高 `repeat_penalty` 就想解決，優先改任務邊界。
4. **模型本身不適合**：換較小或較新的模型底座再測（單一模型底座是本專案設計前提）。

### 8-4 顯示卡記憶體不足（模型載入失敗、系統卡頓）

- 換更小的參數規模或更激進的量化版本。
- 降低 `OLLAMA_CTX`（例如 8192）以減少記憶體佔用。
- `docker-compose.yml` 已設 OLLAMA_KEEP_ALIVE: "5m"（保留模型 5 分鐘加速五人法庭切換，閒置後自動釋放 VRAM）。
- 關閉其他吃 VRAM 的程式（遊戲、繪圖軟體、其他 AI 工具）。

### 8-5 我只是想翻譯一句話，卻開了五人法庭（太慢）

**原因**：任務字串命中了 `_HIGH_IMPACT`／`_COMPLEX` 關鍵字（例如含 `docker`、`部署`、`方案`、`設計`）。

**處理**：
- 這是刻意的保守設計，**不要**為了速度去改 `router.py`（會違反「不得為省 Token 錯誤降級 DIRECT」）。
- 若真的覺得分類不合理，正確做法是走第 6 章流程**提提案**，由你審批後才調整。

### 8-6 一直被回 `NEEDS_INFO`

**原因**：同時命中硬體關鍵字與意圖字（見 5-2）。

**處理**：把已知條件直接寫進 `task` 或 `extra_info`，並去掉問號語氣。例如：
```powershell
$json = @{ task = "GPU 為 RTX 4070 12GB、RAM 32GB，請比較 7B 與 14B 量化模型的取捨"; goal = "模型選型"; extra_info = "OS: Windows 11；已安裝 Docker 28.x" } | ConvertTo-Json
```

### 8-7 瀏覽器打不開 `http://localhost:8080`

```powershell
docker compose ps open-webui
docker compose logs --tail=50 open-webui
```
- 容器不是 `Up` → `docker compose up -d open-webui`。
- 連接埠被佔用（例如其他服務已用 8080）→ 需調整 `docker-compose.yml` 的 `ports`（改完 `docker compose up -d`）。

### 8-8 `http://localhost:8091/process` 連不上或回 500

```powershell
docker compose ps orchestrator
docker compose logs --tail=50 orchestrator
```
- 回 500 通常是模型未下載或名稱不符（見 8-1、8-2）。
- 用 `GET` 測試會回 `501`，這是正常的（它只接受 `POST`）。

### 8-9 我跑了 `/process`，但 `proposals/pending/` 沒有新提案

**這是目前的正確行為**：`/process` 只會寫 `memory/reflections.md` 反思，不會自動產生提案檔。
要實際產生提案，請用第 6-2 節的 `docker compose exec ... create_proposal(...)` 指令。

### 8-10 `python scripts/check_project_map.py` 顯示 FAIL

輸出會明確告訴你是哪一種：
- **索引列出但實際不存在** → 你刪了檔案但沒更新 `PROJECT_MAP.md`，請移除該條目。
- **存在但未被索引** → 你新增了檔案但沒寫進索引，請在對應章節補一行：
  ```markdown
  - `路徑/檔名`：一句話核心職責。
  ```
修完重跑：
```powershell
python scripts/check_project_map.py
```
直到出現 `PASS: PROJECT_MAP.md 與實際結構一致`。

### 8-11 中文變亂碼

- 檔案編碼：一律存成 **UTF-8（無 BOM 亦可）**。
- PowerShell 送中文：務必用 `[Text.Encoding]::UTF8.GetBytes($json)`。
- 終端顯示異常時可先執行：
  ```powershell
  [Console]::OutputEncoding = [Text.Encoding]::UTF8
  ```

### 8-12 想把系統「整個重來」

**警告：以下動作會刪除模型與 Open WebUI 帳號資料，屬於破壞性操作，請先備份 `memory/`。**
```powershell
Copy-Item memory\*.md archive\memory\ -Force
docker compose down
docker compose up -d --build
docker compose exec ollama ollama pull <模型 tag>
```
**不要**在沒有備份的情況下使用 `docker compose down -v`。

---

## 附錄 A：常用指令速查表

| 目的 | 指令 |
| --- | --- |
| 啟動前一鍵體檢 | `python scripts\preflight_check.py` |
| 啟動全部 | `docker compose up -d` |
| 啟動並重建映像 | `docker compose up -d --build` |
| 查看狀態 | `docker compose ps` |
| 停止全部（保留資料） | `docker compose stop` |
| 看總機日誌 | `docker compose logs --tail=50 orchestrator` |
| 列出模型 | `docker compose exec ollama ollama list` |
| 下載模型 | `docker compose exec ollama ollama pull <模型 tag>` |
| 目前載入的模型 | `curl.exe -s http://localhost:11434/api/ps` |
| Gateway 健康檢查 | `curl.exe -s http://localhost:8090/health` |
| 送出任務（完整流程） | `POST http://localhost:8091/process`（PowerShell 範例見 3-2） |
| 終端機對話 | `docker compose exec orchestrator python -m orchestrator.orchestrator "你的問題"` |
| 產生提案 | `docker compose exec -T orchestrator python -c "..."`（見 6-2） |
| 看案件紀錄 | `Get-ChildItem debate\runs\*.md` |
| 看反思紀錄 | `Get-Content memory\reflections.md -Tail 20` |
| 索引一致性檢查 | `python scripts\check_project_map.py` |
| Open WebUI | <http://localhost:8080> |
| n8n | <http://localhost:5678> |

---

## 附錄 B：絕對不能做的事（安全紅線）

1. **不要把任何 API-Key、密碼、Token 寫進** `.env`、`memory/`、`system/`、`PROJECT_MAP.md` 或日誌。
2. **不要修改** `system/core_rules.md`、`system/security_rules.md`、`system/identity.md`、`system/system_prompt.md`、`system/personas/*.md`（這些是唯讀核心）。
3. **不要整份重寫** `memory/rules.md`（只能追加，且必須經你批准）。
4. **不要讓 AI 自行核准提案**：`proposals/approved/` 只能由你本人移動檔案。
5. **不要讓 Gateway 自動搜尋引擎**：只能擷取你明確提供的網址，且 `HUMAN_PRESENCE=true`。
6. **不要把 `memory/`、`system/` 掛載給 n8n 或 research-gateway**。
7. **不要在沒有備份時執行** `docker compose down -v`、刪除 Volume、或清除 `debate/runs/` 與 `proposals/`。
8. **不要建立 `test_*.py` 之類的測試檔**：本專案的驗證一律透過既有入口（`/process`、Ollama API、`scripts/check_project_map.py`）。

> 有任何一項無法確認，就標記為「未確認」，不要假裝已符合要求。這是本專案最重要的態度。
