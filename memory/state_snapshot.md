# 系統狀態快照（State Snapshot）

> 用途：在重大變更前後、或懷疑系統走鐘時，留下一份「當時長什麼樣子」的可回溯紀錄。
> 由**人類**填寫與保存（AI 只讀）。每次填寫請**追加**新區塊，不要覆蓋舊快照。
> 建議同時執行：`python scripts/preflight_check.py`，把結果摘要貼進「環境檢查」欄位。

## 快照範本（複製整段後填寫）

```markdown
### SNAPSHOT-YYYYMMDD-HHMM

- 快照時間：YYYY-MM-DD HH:MM（時區：Asia/Taipei）
- 觸發原因：<例：升級模型前 / 修改 .env 後 / 法庭行為異常>
- 執行者：<你的名字>

#### 環境檢查
- preflight_check 結果：<全部通過 / 紅燈項目：...>
- Docker 引擎版本：<版本號>
- 容器狀態：ollama / open-webui / orchestrator / research-gateway / postgres / n8n → <Up 或 異常>

#### 模型設定
- OLLAMA_MAIN_MODEL：<
- OLLAMA_CTX：<
- OLLAMA_TEMPERATURE：<
- OLLAMA_REPEAT_PENALTY：<
- 已下載模型清單（`ollama list` 摘要）：<

#### 連網政策
- WEB_SEARCH_MODE：<OFF / ASK / AUTO_AFTER_OPT_IN>
- HUMAN_PRESENCE：<true / false>
- 最近一次授權擷取：<網址與時間，或「無」>

#### 記憶狀態
- memory/knowledge.md 行數／最後更新：<
- memory/projects.md 行數／最後更新：<
- memory/rules.md 規則條數：<
- memory/reflections.md 最後一筆時間：<
- memory/scratchpad.md 待辦摘要：<

#### 提案與案件
- proposals/pending/ 待審件數：<
- proposals/approved/ 已核准件數：<
- debate/runs/ 案件數與最近一件 case_id：<

#### 已知風險與待辦
- <例：模型未下載完成 / VRAM 餘裕不足 / 某規則待人工審批>

#### 還原方式
- 記憶還原：`Copy-Item archive\memory\<備份檔> memory\ -Force`
- 設定還原：`Copy-Item .env.bak .env -Force` 後 `docker compose up -d orchestrator research-gateway`
```

## 已保存的快照紀錄

<!-- 請於此線下方追加 SNAPSHOT 區塊，最新的一筆放最上面。 -->
