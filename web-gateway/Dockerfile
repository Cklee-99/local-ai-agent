FROM python:3.11-slim

WORKDIR /app

COPY . web-gateway/

# 本地瀏覽器自動化（Playwright）—— 零第三方 API-Key、服務離線可控。
# 僅擷取使用者授權／提供的目標 URL；絕不自動提交搜尋引擎、規避 CAPTCHA。
# 補齊 Debian slim 缺少的 libatomic1（Playwright 內建 Node 執行檔必需依賴）
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r web-gateway/requirements.txt \
    && python -m playwright install --with-deps chromium

# 啟動命令由 docker-compose.yml 的 research-gateway 服務 `command` 指定：
#   python /app/web-gateway/gateway.py
# （`web-gateway` 含連字號，無法以 `python -m` 方式匯入。）
