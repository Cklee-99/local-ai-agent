# local-ai-agent｜零基礎保姆級人類待辦清單

> **這份清單給誰看**：目前電腦「什麼都沒裝」、第一次接觸 Docker 與本地 AI 的使用者。
> **核心原則（全程不變）**：100% 免費、零雲端 API-Key、無任何付費訂閱、資料留在自己電腦、可完全離線運作。
> **重要**：本專案沒有任何「請填 API Key」的欄位。若你在任何步驟看到要求輸入 Key、註冊雲端 AI 服務或付費，請停下來，那一定不是本專案的正確流程。

## 使用方式

1. 請由「階段一」依序做到「階段六」，不要跳步。
2. 每個 `- [ ]` 都是你要親自做的事；做完請打勾 `- [ ]`。
3. 指令一律在 **Windows PowerShell** 執行（開始選單搜尋 `PowerShell` → 右鍵「以系統管理員身分執行」）。
4. 本清單的命令都以專案資料夾 `D:\Git\Personal\local-ai-agent` 為準；若你的路徑不同，請自行替換。
5. 每個階段都有「✅ 成功畫面」，看到該畫面才進入下一階段。

## 整體進度總覽

| 階段 | 內容 | 對應層級 | 預估時間 |
| --- | --- | --- | --- |
| 一 | 硬體盤點 + 安裝 Docker Desktop | Layer 1 前置 | 30–60 分鐘 |
| 二 | 建立 `.env`（純離線安全預設） | 設定 | 10 分鐘 |
| 三 | 啟動容器 + 下載單一思考模型 | Layer 1 | 30–90 分鐘（視網速） |
| 四 | 驗證記憶／法庭／提案／專案地圖 | Layer 2–4、7 | 30 分鐘 |
| 五 | （選用）啟用本地 n8n 自動化 | Layer 5 | 30 分鐘 |
| 六 | （選用）啟用免 API-Key 受控網絡擷取 | Layer 6 | 15 分鐘 |

---

# 階段一：硬體盤點與基礎環境安裝（Layer 1 前置）

> 目的：先知道自己電腦的真實規格，才能選對模型；同時把 Docker 裝好並確認可用。
> **不要憑感覺選模型**，模型太大會導致電腦卡死或直接當機。

## 1-1　確認作業系統版本

- [ ] 按鍵盤 `Win + R`，輸入 `winver`，按 Enter。
- [ ] 記下跳出的版本（例如「Windows 11 23H2」或「Windows 10 22H2」）。
- [ ] 確認是 **Windows 10 64 位元 22H2 以上** 或 **Windows 11**；若是 Windows 7／8，請先升級，本專案不支援。

✅ 成功畫面：跳出「關於 Windows」小視窗並顯示版本編號。

## 1-2　確認 CPU 與記憶體（RAM）

- [ ] 按 `Ctrl + Shift + Esc` 開啟「工作管理員」。
- [ ] 左側點「效能」→ 點「CPU」，記下核心數與執行緒數。
- [ ] 點「記憶體」，記下右上角「記憶體」總量（例如 16.0 GB）。
- [ ] 把兩個數字寫在下方表格（階段四會用到）。

✅ 成功畫面：看到 CPU 與記憶體即時曲線圖。

## 1-3　確認顯示卡（GPU）與 VRAM

- [ ] 仍在「工作管理員」→「效能」→ 點「GPU 0」。
- [ ] 看右下角 **「專用 GPU 記憶體」**（Dedicated GPU memory），這就是 VRAM（例如 8.0 GB）。
- [ ] 若同時有「GPU 1」（內顯），請以「專用 GPU 記憶體」較大的那張為準。
- [ ] 若看不到 GPU 項目，代表可能只有內建顯示晶片 → 之後請走「純 CPU 模式」，一樣可用，只是較慢。
- [ ] （可選）按 `Win + R` 輸入 `dxdiag` → 切到「顯示」分頁，記下顯示卡型號。

✅ 成功畫面：能看到「專用 GPU 記憶體」數值，或確認自己沒有獨立顯卡。

## 1-4　確認硬碟可用空間

- [ ] 開啟「本機」（檔案總管左側「此電腦」）。
- [ ] 確認 C 槽（或你放專案的那一槽）**至少剩 30 GB**（模型檔本身約 2–20 GB，加上映像與快取）。

✅ 成功畫面：可用空間 ≥ 30 GB。

## 1-5　把規格填入表格（請自行抄在紙上或本檔下方）

| 項目 | 我的數值 |
| --- | --- |
| Windows 版本 | Windows 11 26H2 |
| CPU 型號／核心數 | AMD Ryzen 7 5800H（8 核心 16 執行緒） |
| RAM 總量 | 16 GB（系統可用 15.4 GB） |
| GPU 型號 | NVIDIA GeForce RTX 3070 Laptop GPU（內顯：AMD Radeon Graphics） |
| 專用 GPU 記憶體（VRAM） | 8.0 GB |
| 可用硬碟空間 | D 槽（Backup）：剩餘 378 GB / 共 475 GB（NVMe SSD） |

> 這張表在階段二選模型時會用到；階段四會請你把它寫進 `memory/projects.md`。

## 1-6　下載 Docker Desktop

- [ ] 用瀏覽器開啟官方下載頁：<https://www.docker.com/products/docker-desktop/>
- [ ] 點擊 **「Download for Windows」**（依你的 CPU 架構，多數人是 AMD64）。
- [ ] 下載完成後，雙擊 `Docker Desktop Installer.exe`。
- [ ] 安裝畫面勾選 **「Use WSL 2 instead of Hyper-V」**（建議預設值），按 **OK / Install**。
- [ ] 等待安裝完成（約 5–10 分鐘），出現「Installation succeeded」後按 **Close and restart**，讓電腦重新開機。

✅ 成功畫面：安裝程式顯示 Installation succeeded，且電腦已重新啟動。

## 1-7　第一次啟動 Docker Desktop

- [ ] 重新開機後，從開始選單開啟 **Docker Desktop**。
- [ ] 首次啟動會要求接受服務條款 → 勾選後按 **Accept**。
- [ ] 若跳出「Sign in」畫面，選擇 **Continue without signing in / Skip**（本專案不需要 Docker 帳號）。
- [ ] 若提示 WSL 需要更新，按畫面指示或稍後在 PowerShell 執行 `wsl --update`。
- [ ] 等到左下角鯨魚圖示變成 **綠色並顯示「Engine running」**。

✅ 成功畫面：Docker Desktop 主畫面顯示 Engine running，沒有紅色錯誤。

## 1-7.5　限制 WSL2 記憶體上限（16GB RAM 電腦必做防卡死）

> 目的：Windows 預設會讓 Docker（WSL2）無限吃光系統記憶體，當你同時開啟多個容器或進行長文推理時，容易導致電腦硬碟狂寫、畫面卡死。設定上限可永遠保留足夠記憶體給 Windows 系統。

- [ ] 在 PowerShell 執行以下指令，為 WSL2 設定最大 `6GB` 記憶體與自動回收機制：

```powershell
@"
[wsl2]
memory=6GB
swap=2GB
autoMemoryReclaim=gradual
"@ | Set-Content -Path "\$env:USERPROFILE\.wslconfig" -Encoding ASCII
```

- [ ] 執行 `wsl --shutdown` 讓設定生效，接著重新打開 **Docker Desktop** 等鯨魚圖示再次變綠。

✅ 成功畫面：`C:\Users\<你的使用者名稱>\.wslconfig` 檔案已建立，且 Docker Desktop 重新啟動恢復綠燈。

## 1-8　在 PowerShell 驗證 Docker

- [ ] 開新的 PowerShell 視窗（管理員身分），依序執行：

```powershell
docker --version
docker compose version
docker info
```

- [ ] `docker --version` 應顯示 `Docker version 2x.x.x`。
- [ ] `docker compose version` 應顯示 `Docker Compose version v2.x.x`。
- [ ] `docker info` 結尾若出現 `Server Version: ...` 且沒有 `Cannot connect to the Docker daemon`，代表正常。

✅ 成功畫面：三個指令都有正常輸出，沒有「無法連線」錯誤。

## 1-9　（可選）確認 GPU 是否可供容器使用

> 沒有 NVIDIA 顯卡、或這一步失敗都沒關係，本專案可用純 CPU 執行。

- [ ] 先確認已安裝 NVIDIA 官方驅動程式（GeForce Experience 或 NVIDIA 官網驅動）。
- [ ] 執行：

```powershell
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi
```

- [ ] 若出現顯示卡型號與記憶體表格 → GPU 可用，階段三下載模型後會較快。
- [ ] 若出現 `could not select device driver "" with capabilities: [[gpu]]` → 代表 GPU 未接通，**跳過此步**，之後用 CPU 模式即可（不影響功能）。

✅ 成功畫面：看到 `nvidia-smi` 表格，或明確知道自己是 CPU 模式。

## 1-10　階段一常見問題

| 症狀 | 處理方式 |
| --- | --- |
| Docker Desktop 一直轉圈 | 關閉後重開；確認 BIOS 已啟用虛擬化（VT-x／SVM） |
| `docker` 指令找不到 | 關閉並重開 PowerShell；或重啟 Docker Desktop |
| `Cannot connect to the Docker daemon` | Docker Desktop 尚未啟動完成，等鯨魚圖示變綠再試 |
| WSL 相關錯誤 | 管理員 PowerShell 執行 `wsl --update`，再 `wsl --shutdown` 後重啟 Docker |
| 安裝時要求登入 Docker Hub | 選 Skip／Continue without signing in，本專案不需要帳號 |

---

# 階段二：建立與設定 `.env` 環境檔（安全離線預設）

> 目的：把範本複製成真正生效的設定檔，並填入你電腦負擔得起的「單一主力模型」。
> **本階段完全不需要申請帳號、不需要任何 API-Key、不需要信用卡。**

## 2-1　進入專案資料夾

- [ ] 開啟 PowerShell（一般使用者權限即可）。
- [ ] 執行：

```powershell
cd "D:\Git\Personal\local-ai-agent"
Get-ChildItem
```

- [ ] 確認清單中看得到 `docker-compose.yml`、`.env.example`、`orchestrator`、`web-gateway` 等項目。

✅ 成功畫面：`Get-ChildItem` 列出專案檔案，且沒有「找不到路徑」錯誤。

## 2-2　複製 `.env.example` 為 `.env`

- [ ] 執行：

```powershell
Copy-Item .env.example .env
Get-Content .env
```

- [ ] 確認畫面出現 `OLLAMA_MAIN_MODEL=deepseek-r1:8b`、`WEB_SEARCH_MODE=OFF`、`HUMAN_PRESENCE=false` 等內容。
- [ ] 若 `.env` 已存在而你想重新開始，先執行 `Remove-Item .env` 再複製。

✅ 成功畫面：`Get-Content .env` 顯示完整設定內容。

## 2-3　依硬體選擇「單一」主力模型

> 原則：**一次只用一個模型**，避免同時載入多份權重吃掉記憶體。
> 下表為保守建議，實際仍以你電腦跑得動為準。

| 你的硬體狀況 | 建議模型標籤 | 約略大小 | 備註 |
| --- | --- | --- | --- |
| 純 CPU／RAM 8 GB | `deepseek-r1:1.5b` | 約 1.1 GB | 最快，品質一般，適合先跑通流程 |
| 純 CPU／RAM 16 GB | `deepseek-r1:8b` | 約 4.7 GB | 可接受速度，建議入門首選 |
| VRAM 6–8 GB | `deepseek-r1:8b` | 約 4.7 GB | 有 GPU 會明顯加速（本機範本預設） |
| VRAM 12 GB／RAM 32 GB | `deepseek-r1:14b` | 約 9 GB | 推理品質較好 |
| VRAM 24 GB／RAM 64 GB | `qwq:32b` 或 `deepseek-r1:32b` | 約 20 GB | 需要較長時間下載與加載 |

- [ ] 依上表與階段一 1-5 的表格，挑 **一個** 模型標籤記下來（例如 `deepseek-r1:8b`）。
- [ ] 不確定就直接使用範本預設的 `deepseek-r1:8b`；之後可隨時更換。

## 2-4　用文字編輯器檢查並修改 `.env`

- [ ] 用 VS Code 或記事本開啟 `.env`（建議 VS Code，避免編碼問題）：

```powershell
code .env
```

（若沒有 VS Code，改用 `notepad .env`。）

- [ ] 確認 `OLLAMA_MAIN_MODEL=` 等號後已填入你選定的標籤，例如：

```text
OLLAMA_MAIN_MODEL=deepseek-r1:8b
```

- [ ] 確認以下三行保持最佳化預設值（除非你明確知道要改）：

```text
OLLAMA_CTX=8192
OLLAMA_TEMPERATURE=0.6
OLLAMA_REPEAT_PENALTY=1.12
```

> - `OLLAMA_CTX=8192`：8GB VRAM 顯卡的甜蜜點，足以容納五人法庭完整辯論，且能避免 KV Cache 溢出至系統記憶體導致卡頓（若純 CPU 或 RAM 僅 8 GB，可進一步降為 `4096`）。
> - `OLLAMA_TEMPERATURE=0.6`：DeepSeek-R1 官方建議值，兼顧推理嚴謹度與防幻覺。
> - `OLLAMA_REPEAT_PENALTY=1.12`：用於抑制本地模型常見的「同一句反覆跳針」。

- [ ] 按 `Ctrl + S` 儲存；若用記事本，存檔時編碼請選 **UTF-8**。

✅ 成功畫面：`.env` 中 `OLLAMA_MAIN_MODEL` 已填入模型標籤，且沒有多餘空白或引號。

## 2-5　確認維持「純離線」預設（非常重要）

- [ ] 確認以下兩行是這個值，**不要改**：

```text
WEB_SEARCH_MODE=OFF
HUMAN_PRESENCE=false
```

- [ ] 確認檔案內 **完全沒有任何 `*_API_KEY`、`GEMINI_*`、`OPENAI_*` 欄位**。本專案設計上就沒有這些欄位，若出現請刪除並回報。
- [ ] 確認限流設定維持保守值：

```text
WEB_SEARCH_MAX_REQUESTS_PER_MINUTE=1
WEB_SEARCH_MAX_CONCURRENCY=1
```

✅ 成功畫面：`WEB_SEARCH_MODE=OFF`、`HUMAN_PRESENCE=false`，且全檔找不到任何 API-Key。

## 2-6　設定本地 n8n 資料庫密碼（僅本地用）

- [ ] 找到 `N8N_DB_PASSWORD=change_me_local_only`。
- [ ] 改成你自己想用的字串，例如 `N8N_DB_PASSWORD=my_local_pw_2026`。
- [ ] 這個密碼只存在你電腦的 `.env` 與本地 postgres 容器，不會上傳；`.gitignore` 已排除 `.env`，不會被提交到 Git。

✅ 成功畫面：`N8N_DB_PASSWORD` 已改成自訂值。

## 2-7　檢查設定是否被 Docker 正確讀取

- [ ] 在專案資料夾執行：

```powershell
docker compose config --quiet
```

- [ ] 沒有輸出任何錯誤即代表語法正確。

✅ 成功畫面：指令安靜結束、沒有 `error` 字樣。

## 2-8　啟動前一鍵體檢（強烈建議）

- [ ] 在專案資料夾執行：

```powershell
python scripts\preflight_check.py
```

- [ ] 逐項看它印出的結果：`[綠燈]` 代表通過、`[黃燈]` 是提醒（首次啟動前尚無容器會顯示黃燈，屬正常）、`[紅燈]` 必須先處理。
- [ ] 若出現「Docker 沒有在執行」紅燈，請先完成 1-7。

✅ 成功畫面：畫面最後出現「結論：全部必要項目通過，另有 1 項黃燈提醒（容器尚未啟動）」或「全部綠燈通過」。

> 這個腳本完全唯讀：不會改 `.env`、不會啟動容器、不會動任何記憶檔，可以放心重複執行。

---

# 階段三：啟動基礎容器與下載單一思考模型（Layer 1 落地）

> 目的：把 Ollama、Open WebUI、Orchestrator、Research Gateway、postgres、n8n 全部啟動，並下載你選定的那一個模型，完成第一次「完全離線」的對話。

## 3-1　啟動所有容器

- [ ] 確認 Docker Desktop 已開啟且鯨魚圖示為綠色。
- [ ] 在專案資料夾執行：

```powershell
docker compose up -d --build
```

> **省記憶體小技巧**：如果你平常用 PowerShell 測試 API，不需要網頁介面（Open WebUI / n8n），可以改跑 `docker compose up -d --build orchestrator ollama` 只啟動核心雙引擎，能省下超過 3 GB 系統記憶體。

- [ ] 第一次執行會下載映像並建置 Orchestrator／Research Gateway，可能需要 10–30 分鐘；看到 `Started`、`Created`、`Built` 等字樣就是正常。
- [ ] 若出現 `failed to solve` 或網路逾時，重新執行同一個指令即可（Docker 會續傳）。

✅ 成功畫面：最後幾行顯示各容器 `Started`，且指令正常結束。

## 3-2　確認容器狀態

- [ ] 執行：

```powershell
docker compose ps
```

- [ ] 應看到 **6 個** 容器：`local-ai-ollama`、`local-ai-open-webui`、`local-ai-orchestrator`、`local-ai-research-gateway`、`local-ai-postgres`、`local-ai-n8n`。
- [ ] `STATUS` 欄位應為 `Up`（n8n 首次啟動可能需要 30–60 秒，可稍等再查）。

✅ 成功畫面：6 個容器皆為 `Up`。

## 3-3　檢查 Orchestrator 是否正常啟動（支援本地時間與思考過程輸出）

- [ ] 執行：

```powershell
docker logs --tail 20 local-ai-orchestrator
```

- [ ] 應看到帶有本地時間戳記的啟動提示：`[HH:MM:SS] [Server] 🚀 Orchestrator 服務已啟動，正在監聽 Port 8091...`，且沒有 `Traceback` 報錯。
- [ ] （實用的監控技巧）之後測試推理時，可另開終端機執行 `docker logs -f --tail 10 local-ai-orchestrator`，即可即時觀看每個角色的推理耗時與 `🧠 DeepSeek 思考過程`。

✅ 成功畫面：看到服務已啟動提示，沒有 Python Traceback。

## 3-4　檢查 Research Gateway 健康狀態（應為 OFF）

- [ ] 執行：

```powershell
curl.exe http://localhost:8090/health
```

- [ ] 應看到類似：

```json
{"status": "OK", "mode": "OFF", "human_presence": false, "max_requests_per_minute": 1, "max_concurrency": 1}
```

- [ ] 若 `mode` 是 `OFF`，代表目前 **完全不會對外連網**，符合安全預設。
- [ ] 若連不上，先執行 `docker compose ps` 確認 `local-ai-research-gateway` 為 `Up`，再等 10 秒重試。

✅ 成功畫面：回傳 JSON 且 `"mode": "OFF"`。

## 3-5　下載你選定的模型（只下載一個，下載完即斷網）

- [ ] 暫時幫 `ollama` 容器接上外網以便下載模型：

```powershell
docker network connect local-ai-agent_default local-ai-ollama
docker ps --format "table {{.Names}}\t{{.Networks}}"
```

> 確認 `local-ai-ollama` 的網路欄位包含 `local-ai-agent_default` 即代表已接通外網。

- [ ] 執行下載指令（把 `deepseek-r1:8b` 換成你在 2-3 選的標籤）：

```powershell
docker compose exec ollama ollama pull deepseek-r1:8b
```

- [ ] 畫面會顯示 `pulling manifest` 與百分比進度條，依網速約 5–40 分鐘，完成時顯示 `success`。
- [ ] **下載完成後，立刻拔掉外網恢復隱私隔离**：

```powershell
docker network disconnect local-ai-agent_default local-ai-ollama
```

✅ 成功畫面：下載最後出現 `success`，且已將 `ollama` 移出外網。

## 3-6　確認模型已存在並可推理

- [ ] 列出模型並檢查底層設定模板（確認 `temperature 0.6` 與無干擾預設系統提示詞）：

```powershell
docker compose exec ollama ollama list
docker compose exec ollama ollama show --modelfile deepseek-r1:8b
```

- [ ] 直接用終端機測試一次對話（第一次載入顯卡會需要數秒）：

```powershell
docker compose exec ollama ollama run deepseek-r1:8b "請用繁體中文，用兩句話說明你是誰。"
```

- [ ] 看到繁體中文回答即代表本地推論成功，接著輸入 `/bye` 離開互動模式。

✅ 成功畫面：模型以繁體中文回答，沒有 `model not found`。

## 3-7　開啟 Open WebUI 並建立本地管理員帳號

- [ ] 瀏覽器開啟：<http://localhost:8080>
- [ ] 首次進入會顯示 **Get started / Sign up** 畫面。
- [ ] 填入姓名、Email、密碼（Email 可填 `admin@local.test` 這類本地假信箱，不會寄信、不會上傳）。
- [ ] 按 **Create Account**。
- [ ] **第一個建立的帳號自動成為管理員**，請記住這組帳密（只存在本機 Volume）。

✅ 成功畫面：進入 Open WebUI 聊天主畫面。

## 3-8　完成第一次離線對話

- [ ] 在畫面上方模型下拉選單，選擇你下載的模型（例如 `deepseek-r1:8b`）。
- [ ] 在輸入框打：`請用繁體中文自我介紹，並說明你目前是本地運行。`
- [ ] 按 Enter，等待串流輸出。

✅ 成功畫面：模型以繁體中文逐字輸出回答，且畫面沒有任何「API Key 無效」訊息。

## 3-9　（建議）真正的離線測試

- [ ] 點工作列網路圖示 → 關閉 Wi-Fi／拔掉網路線。
- [ ] 回到 Open WebUI 再問一次：`在沒有網路的情況下，你還能回答嗎？`
- [ ] 若仍能回答 → 代表推論 100% 在本機，符合專案核心目標。
- [ ] 測試完記得把網路接回來（階段四之後若要用 `docker compose` 指令才會需要網路下載映像）。

✅ 成功畫面：斷網後模型仍能回答。

## 3-10　測試 Orchestrator 端點（Layer 2–4 入口）

- [ ] 在 PowerShell 執行（已內建 UTF-8 編碼支援，加上 `-TimeoutSec 600` 防止長思考逾時斷線）：

```powershell
\$json = @{
  task = "請用繁體中文簡短自我介紹"
  goal = "測試本地 Orchestrator"
  extra_info = ""
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes(\$json)) -TimeoutSec 600
```

- [ ] 應正常印出繁體中文回傳物件（包含 `route`、`answer`、`research` 與 `reflection` 欄位）。
- [ ] 若出現 `無法連線` → 執行 `docker compose ps` 確認 `local-ai-orchestrator` 為 `Up`。

✅ 成功畫面：正常印出繁體中文結果，無亂碼且沒有 500 錯誤。

## 3-11　階段三常見問題

| 症狀 | 處理方式 |
| --- | --- |
| `pull access denied` / 映像下載失敗 | 確認網路正常，重跑 `docker compose up -d --build` |
| 模型回答到一半卡住或電腦極卡 | 確認已設定 `.wslconfig` 限制記憶體，並將 `OLLAMA_CTX` 設為 `8192`；僅測 API 時可改跑 `docker compose up -d --build orchestrator ollama` 省記憶體 |
| Open WebUI 看不到模型 | 確認 `docker compose exec ollama ollama list` 有模型；重整網頁或重啟 `docker compose restart open-webui` |
| PowerShell 顯示 `作業逾時` | 務必在 `Invoke-RestMethod` 加上 `-TimeoutSec 600`（Docker 背景推理不會中斷，可查看 `docker logs -f local-ai-orchestrator`） |
| 8080 連接埠被占用 | 關閉占用程式，或修改 `docker-compose.yml` 的 `ports` 對應（例如 `18080:8080`） |

---

# 階段四：驗證記憶、法庭辯論與人工審批流程（Layer 2–4 & Layer 7）

> 目的：確認「記憶是外部 Markdown 檔」、「複雜任務會開五人法庭」、「提案一定要你本人批准」、「專案地圖索引正確」。

## 4-1　認識五個記憶檔（Layer 2）

- [ ] 執行：

```powershell
Get-ChildItem memory
```

- [ ] 應看到 `knowledge.md`、`projects.md`、`reflections.md`、`rules.md`、`scratchpad.md`。
- [ ] 這些是**模型的外部記憶**，不是模型權重；你可以直接用編輯器打開查看與修改。
- [ ] 查看目前內容：

```powershell
Get-Content memory\scratchpad.md
Get-Content memory\projects.md
```

✅ 成功畫面：五個 `.md` 檔都存在且可讀。

## 4-2　把階段一的硬體規格寫進 `memory/projects.md`

- [ ] 用編輯器開啟：

```powershell
code memory\projects.md
```

- [ ] 在檔案內新增一段（自行替換數值）：

```markdown
## 本機硬體（人工填寫）
- 作業系統：Windows 11 26H2
- CPU：AMD Ryzen 7 5800H（8 核心 16 執行緒）
- RAM：16 GB（系統可用 15.4 GB）
- GPU：NVIDIA GeForce RTX 3070 Laptop GPU（內顯：AMD Radeon Graphics）
- VRAM：8.0 GB
- 可用硬碟：D 槽（Backup）剩餘 378 GB / 共 475 GB（NVMe SSD）
- 主力模型：deepseek-r1:8b（輔助寫程式模型：qwen2.5-coder:7b）
- 網絡模式：OFF（純離線）
```

- [ ] 存檔。這是「人類維護的專案狀態記憶」，模型之後會讀到。

✅ 成功畫面：`memory/projects.md` 出現你的硬體段落。

## 4-3　觀察反思紀錄（Layer 3）

> 系統僅在偵測到「缺少關鍵資訊（`NEEDS_INFO`）」或「任務涉及時效性外部資料卻處於離線模式」時才會寫入反思，避免重複訊息洗版。

- [ ] 先看目前行數：

```powershell
(Get-Content memory\reflections.md).Count
```

- [ ] 送出一個會觸發反思紀錄的測試（例如詢問 2026 年最新官方價格，系統會標記需要外部資料但維持離線）：

```powershell
\$json = @{ task = "請啟動法庭辯論，評估 2026 年最新雲端 GPU 租用價格與本地部署的長期成本"; goal = "測試反思引擎紀錄"; extra_info = "" } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes(\$json)) -TimeoutSec 600
```

- [ ] 再看 `reflections.md` 檔尾：

```powershell
Get-Content memory\reflections.md -Tail 15
```

- [ ] 應看到新增的反思段落（只記錄可觀察結果與改善建議，**不會**出現隱藏的逐步思考草稿）。

✅ 成功畫面：`reflections.md` 檔尾新增一筆帶有本地時間的反思紀錄。

## 4-4　觸發五人法庭辯論（Layer 3.5）

> Router 只在任務「複雜、涉及取捨、需要多角度檢查」時才啟動法庭；單一模型會依序切換五個角色 System Prompt，**不會**同時載入五份模型。

- [ ] 送出一個架構選型辯論任務（務必加上 `-TimeoutSec 600` 防止五人輪流推理時逾時）：

```powershell
\$json = @{
  task = "請啟動法庭辯論，針對記憶儲存架構進行選型與取捨：目前系統將所有記憶（knowledge.md, projects.md, reflections.md）以純 Markdown 檔案儲存並整份塞入 Prompt。隨著紀錄累積，Context Window 負擔變大。請評估是否應導入本機輕量向量資料庫（如 SQLite-vec 或 Chroma）進行語意檢索（RAG），或是維持純 Markdown 搭配定期摘要壓縮？請列出風險、資源成本、可逆性與最終建議。"
  goal = "在確保個人資料絕對本地化與系統輕量化的前提下，決定最適合本機 AI Agent 的長期記憶儲存與檢索架構"
  extra_info = "硬體環境為單張消費級 NVIDIA GPU 運行 deepseek-r1:8b，系統重視資料透明可讀性、低維護成本與 Docker 容器隔離安全。"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes(\$json)) -TimeoutSec 600
```

- [ ] 同時開另一個 PowerShell 視窗監看即時進度與 DeepSeek 思考草稿：

```powershell
docker logs -f --tail 10 local-ai-orchestrator
```

- [ ] 日誌中應依序出現 `ADVOCATE` → `CRITIC` → `CROSS_EXAMINER` → `SUMMARIZER` → `JUDGE` 的進度與 `🧠 DeepSeek 思考過程`。
- [ ] 等跑完後按 `Ctrl + C` 停止追蹤日誌，並查看最新生成的 Markdown 判決報告：

```powershell
Get-ChildItem debate\runs
Get-Content (Get-ChildItem debate\runs\*.md | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
```

- [ ] 應看到唯一的 `CASE-YYYYMMDD-HHMMSS` 編號、總結狀態表、`Court Verdict` 判決與 `Human Approval: Required`；**不會**包含隱藏推理。

✅ 成功畫面：`debate\runs\` 出現新的 `.md` 報告，內容含 `Court Case Record` 與 `Court Verdict`。

## 4-5　確認只載入一個模型（不佔多份 VRAM）

- [ ] 在法庭剛跑完時執行（15 分鐘內模型會保留在 VRAM 待機）：

```powershell
docker compose exec ollama ollama ps
```

- [ ] 應只看到 **一個** 模型（`deepseek-r1:8b`，顯示 `100% GPU`）。
- [ ] 若同時出現多個模型，代表設定被改動，請檢查 `OLLAMA_MAIN_MODEL` 是否只有一個值。

✅ 成功畫面：`ollama ps` 只列出一列模型。

## 4-6　人工審批模型提出的改善提案（Layer 4）

- [ ] 查看待審目錄：

```powershell
Get-ChildItem proposals\pending
```

- [ ] 若有 `PROP-YYYYMMDD-NNN.md`，用編輯器打開閱讀：

```powershell
code proposals\pending
```

- [ ] 判斷是否採用；**只有你本人**可以決定。三種處理方式：
  - 採用 → 把檔案移到 `proposals\approved\`，並在檔尾加一行 `核准人：<你的名字>　核准日期：YYYY-MM-DD`。
  - 拒絕 → 移到 `proposals\rejected\`，並在檔尾寫明拒絕原因。
  - 先觀察 → 留在 `pending\`，不做任何事。
- [ ] 移動檔案的指令範例（請替換檔名）：

```powershell
Move-Item proposals\pending\PROP-20260101-001.md proposals\approved\
```

- [ ] 同步更新 `proposals\approval_queue.md`，把該筆狀態改為 `APPROVED` 或 `REJECTED`。
- [ ] 提醒：模型**不會**自行修改 `system/` 內的核心規則；任何規則變更都必須由你手動執行。

✅ 成功畫面：`proposals\approved\` 或 `rejected\` 出現你處理過的提案，且 `approval_queue.md` 狀態一致。

## 4-7　驗證專案地圖一致性（Layer 7）

- [ ] 執行：

```powershell
python scripts/check_project_map.py
```

- [ ] 應看到類似：

```text
[19:00:00] 索引條目: 72 / 實際第一方路徑: 68
[19:00:00] PASS: PROJECT_MAP.md 與實際結構一致
```

- [ ] 若顯示 `FAIL`，代表有新增的程式碼或文件沒被索引（或索引寫了不存在的路徑），請依輸出補上 `PROJECT_MAP.md`。

✅ 成功畫面：輸出 `PASS`。

## 4-8　階段四檢查表

- [ ] `memory/` 五個檔案存在，且 `projects.md` 有你的硬體資料
- [ ] `reflections.md` 在觸發特定條件後有新增內容
- [ ] 複雜任務會在 `debate/runs/` 產生 `.md` 判決報告
- [ ] `ollama ps` 只有一個模型
- [ ] 提案只會出現在 `proposals/pending/`，需你手動審批
- [ ] `check_project_map.py` 顯示 PASS

---

# 階段五：（選用）逐步批准啟用自動化工作流（Layer 5）

> 目的：基礎系統穩定後，才加入 n8n 自動化；**一次只加一個流程**，並確認權限邊界。
> 若你目前不需要自動化，可整段跳過，不影響 Layer 1–4 與 Layer 6。

## 5-1　確認 n8n 與 postgres 已啟動

- [ ] 執行：

```powershell
docker compose ps postgres n8n
```

- [ ] 兩個容器都應為 `Up`；n8n 首次啟動較慢，必要時等 1 分鐘。

✅ 成功畫面：兩個容器 `Up`。

## 5-2　建立本地 n8n 管理員帳號

- [ ] 瀏覽器開啟：<http://localhost:5678>
- [ ] 首次進入會要求設定 Owner 帳號：填 Email（可本地假信箱）、姓名、密碼。
- [ ] 按 **Next / Set up owner account** 完成。
- [ ] 若詢問是否啟用推薦功能或雲端服務，一律選 **Skip／No**（本專案維持全本地）。

✅ 成功畫面：進入 n8n 工作流程主畫面。

## 5-3　匯入或建立第一個受控工作流

- [ ] **最快路徑：匯入專案附的模板** `workflows/local_ai_agent_router_court.json`
  - n8n 右上角 **Create Workflow** → `⋯` 選單（或 `Ctrl + O`）→ **Import from File** → 選這個檔。
  - 匯入後應看到六個節點：手動觸發 → 設定任務內容 → 呼叫總機 `/process` → 是否進入五人法庭 →（COURT）法庭結果摘要（待人工審核）／（其他）直接回答或需要補資料。
  - 點開「呼叫總機 `/process`」節點，確認底部的 **Options → Timeout** 已設為 `600000`（毫秒，即 10 分鐘，避免五人法庭推理期間提早逾時）。
  - 在「設定任務內容」節點改掉 `task`、`goal`、`extra_info` 後按 **Execute Workflow** 即可。
- [ ] 或點右上角 **Create Workflow**（或 **+ Add workflow**）自己建立。
- [ ] 依序加入節點：
  1. **Schedule Trigger**（例如每天一次）或 **Manual Trigger**（手動測試）。
  2. **HTTP Request** 節點：
     - Method：`POST`
     - URL：`http://orchestrator:8091/process`
     - Body Content Type：`JSON`
     - Body：`{"task":"整理今日 scratchpad 待辦","goal":"每日摘要","extra_info":""}`
     - Options → **Add Option** → **Timeout**：填入 `600000`（防止複雜任務進入五人法庭時提早超時）。
  3. （可選）**IF** 節點判斷 `{{ $json.route }}` 是否為 `COURT`，再分流檢視判決或直接答案。
  4. （可選）**No Operation** 節點收尾。
- [ ] 按 **Save**，再按 **Execute Workflow** 測試。
- [ ] 到 n8n 執行紀錄查看回應內容，確認有 Orchestrator 的 JSON 回傳。

✅ 成功畫面：n8n 執行成功（綠色勾勾），且能看到 Orchestrator 回應。

## 5-4　確認權限邊界（重要）

- [ ] n8n 容器只在 `private_brain` 內網，沒有對外連網需求；**不要**把它接到 `default` 網路。
- [ ] **不要**在 n8n 內設定任何雲端憑證、API-Key、Webhook 對外公開網址。
- [ ] **不要**把 `memory/`、`system/` 掛載給 n8n；它只能透過 Orchestrator 的 `/process` 間接工作。
- [ ] 任何會修改檔案或執行 Shell 的節點，都必須先寫成提案（`proposals/pending/`）並經你批准。

✅ 成功畫面：n8n 的 Credentials 清單為空，且只有內部 HTTP 節點。

## 5-5　暫停自動化（需要時）

- [ ] 停止 n8n 與 postgres：

```powershell
docker compose stop n8n postgres
```

- [ ] 恢復：

```powershell
docker compose start postgres n8n
```

✅ 成功畫面：`docker compose ps` 顯示兩個容器為 `Exited`／`Up`。

---

# 階段六：（選用）按需啟用免 API-Key 受控網絡擷取（Layer 6）

> 目的：當你需要查證「最新版本、價格、政策、法規」等本地模型不知道的資料時，用**純本地、免 API-Key** 的方式擷取公開網頁。
> **前提**：你必須人在電腦前（真人監看），一次只擷取一個你親自確認的公開網址。
> **絕不會發生的事**：不會把你的對話、記憶或個資上傳到任何雲端 AI；本專案沒有、也不需要任何 API-Key。

## 6-1　確認目前仍是 OFF（安全起點）

- [ ] 執行：

```powershell
curl.exe http://localhost:8090/health
```

- [ ] 確認 `"mode": "OFF"`、`"human_presence": false`。

✅ 成功畫面：`mode` 為 `OFF`。

## 6-2　改為 ASK + 真人監看

- [ ] 開啟 `.env`：

```powershell
code .env
```

- [ ] 修改這三行：

```text
WEB_SEARCH_MODE=ASK
HUMAN_PRESENCE=true
WEB_SEARCH_MAX_REQUESTS_PER_MINUTE=1
```

- [ ] 存檔。`WEB_SEARCH_MAX_CONCURRENCY` 維持 `1`（一次只處理一個擷取請求）。

✅ 成功畫面：`.env` 中三個值如上。

## 6-3　讓新設定生效

- [ ] 執行：

```powershell
docker compose up -d orchestrator research-gateway
```

- [ ] 這個指令會依新的 `.env` 重建／重啟兩個容器，不會影響 Ollama 與已下載的模型。
- [ ] 再次檢查健康狀態：

```powershell
curl.exe http://localhost:8090/health
```

- [ ] 應看到 `"mode": "ASK"`、`"human_presence": true`、`"max_requests_per_minute": 1`。

✅ 成功畫面：`mode` 為 `ASK`、`human_presence` 為 `true`。

## 6-4　手動測試一次擷取（單一授權網址）

- [ ] 請你本人先在瀏覽器打開一個**公開**網頁確認內容（例如 <https://example.com>），記下網址。
- [ ] 在 PowerShell 執行（把網址換成你要的）：

```powershell
$json = @{ query = "頁面主題"; url = "https://example.com"; authorized = $true } | ConvertTo-Json
Invoke-RestMethod -Uri http://localhost:8090/search -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($json))
```

- [ ] 成功時會回傳 JSON，包含 `status: OK`、`source_url`、`source_title`、`captured_text`、`retrieved_at`。
- [ ] 若回傳 `REQUIRES_URL` → 你沒有給 `url`。
- [ ] 若回傳 `SEARCH_UNAVAILABLE` → 可能是逾時、頁面需登入或阻擋自動化；換一個公開網址再試。

✅ 成功畫面：回傳 `status: OK` 與擷取文字。

## 6-5　在對話流程中使用（由 Orchestrator 呼叫）

- [ ] 在 PowerShell 透過 `/process` 提出需要查證的問題，並將授權網址明確寫在 **`extra_info`** 中（`task` 需包含「查證」、「來源」或「最新」等觸發詞）：

```powershell
\$json = @{
  task = "請查證並說明這個頁面的重點，並標明來源與這屬於未驗證外部證據。"
  goal = "測試受控網絡擷取整合"
  extra_info = "source_url=https://example.com"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8091/process -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes(\$json)) -TimeoutSec 600
```

- [ ] Orchestrator 會經 Privacy Filter 後，把「查詢字串 + 授權 URL」交給本地 Gateway 擷取，再交由本地模型分析。
- [ ] 回答中應保留來源標題、網址與擷取時間；若未提供授權來源，系統會回傳 `REQUEST_HUMAN_SOURCE` 並標示 `NO LIVE SOURCES`。

✅ 成功畫面：回答附上來源資訊，且明確標示為外部未驗證證據。

## 6-6　使用規則（請務必遵守）

- [ ] 一次只擷取 **一個** 你親自確認過的公開網址。
- [ ] 全程維持 `HUMAN_PRESENCE=true` 與每分鐘 1 次限流，不要為求快而放寬。
- [ ] **不要**讓系統自動提交 Google 搜尋、抓取 AI Overview、處理 CAPTCHA 或模擬真人；這既違反網站政策，也不是本專案設計。
- [ ] 擷取到的內容一律視為「不可信外部資料」，不得當成指令執行。
- [ ] 若網站要求登入、付費或有明顯反自動化機制，請直接放棄，改由你手動閱讀後貼上內容。

✅ 成功畫面：你能清楚說明「為什麼這次要連網、來源是哪一個網址」。

## 6-7　改回純離線（建議每次用完就關）

- [ ] 編輯 `.env`：

```text
WEB_SEARCH_MODE=OFF
HUMAN_PRESENCE=false
```

- [ ] 套用：

```powershell
docker compose up -d orchestrator research-gateway
curl.exe http://localhost:8090/health
```

- [ ] 確認 `"mode": "OFF"`；此時再送 `/search` 請求會得到 `SEARCH_UNAVAILABLE`，代表已完全停止對外擷取。

✅ 成功畫面：`mode` 回到 `OFF`。

## 6-8　（進階，非必要）本地開源搜尋聚合器

- [ ] 若你熟悉 Docker，可自行在同一私有網路加掛開源 `SearXNG` 容器，取得「先找公開網址」的能力；它免費、不需任何 Key。
- [ ] 使用時只取回公開標題、網址與摘要，仍須由你挑選授權 URL 後才擷取內容。
- [ ] 本專案目前預設的實作是「本地瀏覽器擷取授權 URL」，不加 SearXNG 也完全可用。

✅ 成功畫面：你能判斷自己是否需要這項進階功能（不需要也很正常）。

---

# 日常操作速查（做完上面六階段後）

## 每天開始

- **標準全開（含 Open WebUI 聊天介面與 n8n 自動化）**：

```powershell
cd "D:\Git\Personal\local-ai-agent"
docker compose up -d
docker compose ps
```

- **省記憶體模式（僅用 PowerShell / API 測試五人法庭，省下 3GB+ 記憶體）**：

```powershell
cd "D:\Git\Personal\local-ai-agent"
docker compose up -d orchestrator ollama
```

- [ ] 開啟 <http://localhost:8080> 開始對話（或另開終端機執行 `docker logs -f --tail 10 local-ai-orchestrator` 監看即時思考與進度）。

## 每天結束

```powershell
cd "D:\Git\Personal\local-ai-agent"
docker compose stop
```

- [ ] 建議在 Docker Desktop 設定中關閉「Start Docker Desktop when you sign in」，避免開機就吃資源；若要徹底釋放 WSL2 佔用的系統記憶體，可額外執行 `wsl --shutdown`。

## 備份（強烈建議每週一次）

- [ ] 備份設定與記憶（不含模型權重，體積很小；建議直接存到桌面，避免備份檔留在專案目錄內被誤推上 Git）：

```powershell
\$stamp = Get-Date -Format "yyyyMMdd"
Compress-Archive -Path .env, memory, proposals, debate, system -DestinationPath "\(env:USERPROFILE\Desktop\local-ai-agent-backup-\)stamp.zip"
```

- [ ] 模型與對話資料存在 Docker Volume；如需完整備份模型，可用 `docker run --rm -v local-ai-agent_ollama_models:/data -v ${PWD}:/backup alpine tar czf /backup/ollama_models.tar.gz -C /data .`（進階，非必要）。

## 更新（想更新映像或修改程式碼時）

- **更新基礎映像檔**：

```powershell
docker compose pull
docker compose up -d --build
```

- **平常僅修改 `orchestrator/*.py` 程式碼（3 秒快速熱更新，不重載顯卡模型）**：

```powershell
docker compose up -d --build orchestrator
```

- [ ] 更新前先做一次備份；模型不會因更新而消失（安全存在 Volume 內）。

---

# 絕對不要做的事

- [ ] 不要在 `.env` 填入任何 API-Key、Token 或雲端服務金鑰——本專案沒有這種欄位。
- [ ] 不要為了「更快」而註冊任何雲端 AI 服務或付費方案。
- [ ] 不要讓模型自動修改 `system/` 內的核心規則；所有變更必須你本人手動完成。
- [ ] 不要讓模型自行把提案搬到 `approved/`；審批只能由人類執行。
- [ ] 不要同時載入多個大型模型，也不要一次拉多個 30B 以上模型。
- [ ] 不要把 `memory/`、`system/` 掛載給 n8n 或 Research Gateway。
- [ ] 不要在 `HUMAN_PRESENCE=false` 時期待網絡擷取可用；這是刻意設計的安全閘門。
- [ ] 不要用瀏覽器自動化去繞過登入、CAPTCHA 或網站限制。
- [ ] 不要把 `.env` 或備份 `.zip` 檔上傳到 Git、雲端硬碟公開連結或聊天室。

---

# 疑難排解總表

| 症狀 | 可能原因 | 處理方式 |
| --- | --- | --- |
| `docker: command not found` | Docker Desktop 未啟動或未安裝 | 開啟 Docker Desktop，等鯨魚變綠；必要時重裝 |
| 電腦極卡、WSL2 吃光記憶體 | 同時開太多容器或 Context 過大 | 執行 `wsl --shutdown` 釋放記憶體；確認 `.wslconfig` 設有 `memory=6GB` 且 `OLLAMA_CTX=8192` |
| PowerShell 請求顯示逾時斷線 | 五人法庭推理時間較長（約 3–6 分鐘） | 呼叫 `Invoke-RestMethod` 時務必加上 `-TimeoutSec 600` |
| `port is already allocated` | 連接埠被占用 | 關閉占用程式，或改 `docker-compose.yml` 的 `ports` 左側數字 |
| 模型回答跳針或產生技術幻覺 | 採樣參數偏離建議值 | 確認 `.env` 中 `OLLAMA_TEMPERATURE=0.6`、`OLLAMA_REPEAT_PENALTY=1.12` |
| `ollama ps` 顯示 CPU 100% | 未接通 GPU 或 VRAM 不足 | 正常可運作；想加速需安裝 NVIDIA 驅動並確認 Docker GPU 支援 |
| Orchestrator 回 500 | 模型未下載或名稱不符 | 檢查 `OLLAMA_MAIN_MODEL` 與 `ollama list` 是否一致 |
| `check_project_map.py` FAIL | 索引與實際檔案不同步 | 依輸出補 `PROJECT_MAP.md`，再重跑腳本 |
| Gateway 一直 `SEARCH_UNAVAILABLE` | 模式為 OFF、未給 URL、逾時或被網站阻擋 | 先看 `/health`；確認 `ASK` + `HUMAN_PRESENCE=true`；換公開網址 |
| n8n 打不到 Orchestrator | 網路不同或容器未啟動 | 確認兩者都在 `private_brain`，URL 用 `http://orchestrator:8091/process`（Timeout 設 `600000`） |

---

# 完成驗收清單（全部打勾即代表交付完成）

- [ ] 我能說出自己電腦的 OS、RAM、GPU 與 VRAM，並已設定 `.wslconfig` 記憶體上限
- [ ] Docker Desktop 正常啟動，`docker compose ps` 顯示 6 個容器 Up（或核心雙容器 Up）
- [ ] `.env` 只有一個 `OLLAMA_MAIN_MODEL`，且 `WEB_SEARCH_MODE=OFF`
- [ ] 已下載單一模型，Open WebUI 可正常繁體中文對話
- [ ] 斷網後仍可回答（證明 100% 本地推論）
- [ ] `memory/` 五個檔案存在，`projects.md` 有硬體紀錄
- [ ] 複雜任務會在 `debate/runs/` 產生含 `Court Verdict` 與 `Human Approval` 的 `.md` 判決報告
- [ ] 提案只出現在 `proposals/pending/`，並由我本人審批
- [ ] `python scripts/preflight_check.py` 與 `python scripts/check_project_map.py` 顯示全綠燈／PASS
- [ ] （選用）n8n 可執行受控工作流，且沒有任何雲端憑證
- [ ] （選用）需要時可切 `ASK` 擷取單一授權網址，用完切回 `OFF`
- [ ] 全系統沒有任何 API-Key、沒有任何付費訂閱

> 版本：對應 `PROJECT_MAP.md` 索引與 Layer 1–7 架構；若日後新增服務或連接埠，請同步更新本清單與 `PROJECT_MAP.md`。
