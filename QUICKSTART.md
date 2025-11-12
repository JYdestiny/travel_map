# Docker 快速开始指南

## 快速构建和运行

### 1. 构建镜像

```bash
# 基本构建
docker build -t travel-map:latest .

# 或使用构建脚本
./docker-build.sh
```

### 2. 运行容器

```bash
# 简单运行
docker run -d -p 5000:5000 --name travel-map travel-map:latest

# 带数据持久化
docker run -d \
  -p 5000:5000 \
  --name travel-map \
  -v travel-map-db:/app/instance \
  -v travel-map-files:/app/uploads \
  travel-map:latest
```

### 3. 访问应用

打开浏览器访问: http://localhost:5000

## 上传到Docker Hub

### 步骤1: 登录Docker Hub

```bash
docker login
```

### 步骤2: 标记镜像

```bash
# 替换 your-username 为你的Docker Hub用户名
docker tag travel-map:latest your-username/travel-map:latest
docker tag travel-map:latest your-username/travel-map:v1.0.0
```

### 步骤3: 推送镜像

```bash
docker push your-username/travel-map:latest
docker push your-username/travel-map:v1.0.0
```

### 步骤4: 在其他地方使用

```bash
# 拉取镜像
docker pull your-username/travel-map:latest

# 运行容器
docker run -d -p 5000:5000 your-username/travel-map:latest
```

## 使用构建脚本（推荐）

```bash
# 设置Docker Hub用户名
export DOCKER_USERNAME=your-username

# 构建并推送（交互式）
./docker-build.sh v1.0.0
```

## 使用Docker Compose

```bash
# 启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

## 常用命令

```bash
# 查看运行中的容器
docker ps

# 查看日志
docker logs travel-map

# 停止容器
docker stop travel-map

# 删除容器
docker rm travel-map

# 查看镜像
docker images | grep travel-map

# 删除镜像
docker rmi travel-map:latest
```

## 故障排查

如果遇到问题，查看详细文档: [DOCKER.md](./DOCKER.md)

