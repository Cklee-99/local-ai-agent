# Memory — Scratchpad｜短期工作筆記及待處理事項

> 允許 AI Append（第 5.1 節）。不得存放隱藏推理；定期由人類整理。

## 待處理
- 收集硬體資訊（OS / CPU / GPU / VRAM / RAM / 磁碟 / Docker）以選出主力模型與量化版（第 16 節）。
- 選定主力模型後在 Ollama 內 pull，並在部署紀錄標記 Model Tag、Prompt Version、Token、耗時（第 9.8 節）。
- 決定 WEB_SEARCH_MODE（OFF / ASK / AUTO_AFTER_OPT_IN）與是否啟用本地 Research Gateway（Playwright，真人監看）。
- 啟用擷取時：HUMAN_PRESENCE=true + 使用者授權 URL；測試限流、Timeout、擷取失敗回退（零 API-Key）。
