FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 开发环境专用配置（生产环境需移除）
RUN apt-get update && apt-get install -y --no-install-recommends \
    watchdog && \
    rm -rf /var/lib/apt/lists/*