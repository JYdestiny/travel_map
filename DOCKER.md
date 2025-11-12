# Docker 部署指南

本文档说明如何将旅行地图应用打包成Docker镜像并部署。

## 文件说明

- `Dockerfile`: Docker镜像构建文件
- `.dockerignore`: 构建时忽略的文件
- `docker-compose.yml`: Docker Compose配置文件（可选）

## 构建Docker镜像

### 1. 基本构建

```bash
# 构建镜像
docker build -t travel-map:latest .

# 或者指定标签
docker build -t travel-map:v1.0.0 .
```

### 2. 查看构建的镜像

```bash
docker images | grep travel-map
```

## 运行容器

### 方式一：直接运行

```bash
# 运行容器
docker run -d \
  --name travel-map \
  -p 5000:5000 \
  -v $(pwd)/instance:/app/instance \
  -v $(pwd)/uploads:/app/uploads \
  travel-map:latest
```

### 方式二：使用Docker Compose（推荐）

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

## 上传到Docker仓库

### 1. 登录Docker Hub

```bash
docker login
```

### 2. 标记镜像

```bash
# 格式: docker tag <本地镜像名> <仓库用户名>/<镜像名>:<标签>
docker tag travel-map:latest your-username/travel-map:latest
docker tag travel-map:latest your-username/travel-map:v1.0.0
```

### 3. 推送到Docker Hub

```bash
# 推送latest标签
docker push your-username/travel-map:latest

# 推送版本标签
docker push your-username/travel-map:v1.0.0
```

### 4. 在其他地方拉取并运行

```bash
# 拉取镜像
docker pull your-username/travel-map:latest

# 运行容器
docker run -d \
  --name travel-map \
  -p 5000:5000 \
  -v travel-map-instance:/app/instance \
  -v travel-map-uploads:/app/uploads \
  your-username/travel-map:latest
```

## 使用私有仓库

### 阿里云容器镜像服务

```bash
# 登录（需要先配置）
docker login --username=your-username registry.cn-hangzhou.aliyuncs.com

# 标记镜像
docker tag travel-map:latest registry.cn-hangzhou.aliyuncs.com/your-namespace/travel-map:latest

# 推送
docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/travel-map:latest
```

### 腾讯云容器镜像服务

```bash
# 登录
docker login ccr.ccs.tencentyun.com

# 标记并推送
docker tag travel-map:latest ccr.ccs.tencentyun.com/your-namespace/travel-map:latest
docker push ccr.ccs.tencentyun.com/your-namespace/travel-map:latest
```

## 数据持久化

### 使用卷挂载（推荐）

```bash
docker run -d \
  --name travel-map \
  -p 5000:5000 \
  -v travel-map-db:/app/instance \
  -v travel-map-files:/app/uploads \
  travel-map:latest
```

### 使用本地目录挂载

```bash
docker run -d \
  --name travel-map \
  -p 5000:5000 \
  -v $(pwd)/instance:/app/instance \
  -v $(pwd)/uploads:/app/uploads \
  travel-map:latest
```

## 环境变量配置

可以通过环境变量配置应用：

```bash
docker run -d \
  --name travel-map \
  -p 5000:5000 \
  -e FLASK_ENV=production \
  -e FLASK_HOST=0.0.0.0 \
  -e FLASK_PORT=5000 \
  travel-map:latest
```

## 查看日志

```bash
# 查看容器日志
docker logs travel-map

# 实时查看日志
docker logs -f travel-map

# 查看最近100行日志
docker logs --tail 100 travel-map
```

## 停止和删除

```bash
# 停止容器
docker stop travel-map

# 删除容器
docker rm travel-map

# 删除镜像
docker rmi travel-map:latest
```

## 生产环境建议

1. **使用生产级WSGI服务器**（如Gunicorn）：
   ```dockerfile
   # 在requirements.txt中添加
   gunicorn==21.2.0
   
   # 修改CMD
   CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
   ```

2. **使用反向代理**（如Nginx）处理静态文件和SSL

3. **配置健康检查**（已在docker-compose.yml中配置）

4. **设置资源限制**：
   ```yaml
   deploy:
     resources:
       limits:
         cpus: '1'
         memory: 512M
   ```

5. **使用环境变量管理敏感信息**（如SECRET_KEY）

## 故障排查

### 容器无法启动

```bash
# 查看容器状态
docker ps -a

# 查看详细日志
docker logs travel-map

# 进入容器调试
docker exec -it travel-map /bin/bash
```

### 端口被占用

```bash
# 修改端口映射
docker run -d -p 8080:5000 travel-map:latest
```

### 数据库文件丢失

确保使用卷挂载持久化数据：
```bash
-v travel-map-db:/app/instance
```

