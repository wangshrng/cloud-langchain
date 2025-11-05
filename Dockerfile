# 构建阶段
FROM python:3.12.9-slim as builder

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

# 创建日志目录
RUN mkdir -p /logs

# 创建非 root 用户
RUN groupadd --system appuser && useradd --system -g appuser appuser

# 给日志目录设置权限
RUN chown -R appuser:appuser /logs

# 配置系统源为清华源
RUN echo 'deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bullseye main contrib non-free' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.tuna.tsinghua.edu.cn/debian/ bullseye-updates main contrib non-free' >> /etc/apt/sources.list && \
    echo 'deb https://mirrors.tuna.tsinghua.edu.cn/debian-security bullseye-security main contrib non-free' >> /etc/apt/sources.list && \
    apt-get update

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 配置 pip 使用清华源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# 复制依赖文件
COPY requirements.txt .

# 创建虚拟环境并安装依赖
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"


# 先安装轻量包
RUN pip install --no-cache-dir fastapi uvicorn gunicorn python-multipart pydantic pydantic-settings python-dotenv requests

# 再安装 torch（CPU 版）
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# 最后安装剩下的
RUN pip install --no-cache-dir -r requirements.txt gunicorn



# 运行阶段
FROM python:3.12.9-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PATH="/opt/venv/bin:$PATH"

# 创建日志目录和用户
RUN mkdir -p /logs && touch /logs/app.log
RUN groupadd --system appuser && useradd --system -g appuser appuser
RUN chown -R appuser:appuser /logs

COPY --from=builder /opt/venv /opt/venv
COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8081

CMD ["/opt/venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8081"]