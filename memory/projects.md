# Memory — Projects｜專案狀態及已確認決策

> AI 只讀；可提出修改。未批准內容不得當成事實（第 3.1 節）。

## 專案：local-ai-agent 部署

- 狀態: 框架實作完成，初始部署待硬體評估
- 已確認決策: 採用單模型底座、五角色法庭、獨立本地 Research Gateway（零 API-Key）
- 待確認: 主力模型、量化版本、num_ctx 實際上線、WEB_SEARCH_MODE 授權模式
- 限制: 未量測目前硬體 VRAM / RAM / Docker 狀態（第 1、16 節必須先檢查）

## 本機硬體
- 作業系統：Windows 11 26H2
- CPU：AMD Ryzen 7 5800H（8 核心 16 執行緒）
- RAM：16 GB（系統可用 15.4 GB）
- GPU：NVIDIA GeForce RTX 3070 Laptop GPU（內顯：AMD Radeon Graphics）
- VRAM：8.0 GB
- 可用硬碟：D 槽（Backup）剩餘 378 GB / 共 475 GB（NVMe SSD）
- 主力模型：deepseek-r1:8b（輔助寫程式模型：qwen2.5-coder:7b）
- 網絡模式：OFF（純離線）