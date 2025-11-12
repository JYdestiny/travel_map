# 使用Python 3.12作为基础镜像
FROM python:3.12-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=app.py \
    FLASK_ENV=production

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p uploads/avatars uploads/travels instance

# 暴露端口
EXPOSE 5000

# 创建启动脚本
RUN echo '#!/bin/bash\n\
set -e\n\
# 初始化数据库和城市数据（如果数据库不存在）\n\
python init_cities.py || true\n\
# 启动应用\n\
exec python app.py\n\
' > /app/docker-entrypoint.sh && \
    chmod +x /app/docker-entrypoint.sh

# 设置启动命令
ENTRYPOINT ["/app/docker-entrypoint.sh"]

