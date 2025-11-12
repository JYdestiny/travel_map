#!/bin/bash

# 旅行地图应用启动脚本

echo "🚀 启动旅行地图应用..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到Python3，请先安装Python"
    exit 1
fi

# 检查依赖
if [ ! -f "travel_map.db" ]; then
    echo "📦 初始化数据库和城市数据..."
    python3 init_cities.py
fi

# 启动应用
echo "✅ 启动Flask应用..."
python3 app.py

