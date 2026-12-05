FROM python:3.11-slim

WORKDIR /app

# 確保日誌即時輸出至 docker logs，且終端機支援繁體中文不變問號
ENV PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    LANG=C.UTF-8

COPY . orchestrator/

# 啟動命令由 docker-compose.yml 的 orchestrator 服務 `command` 指定：
#   python -u -m orchestrator.serve
