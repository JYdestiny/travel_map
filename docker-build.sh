#!/bin/bash

# Docker镜像构建和推送脚本

set -e

# 配置
IMAGE_NAME="travel-map"
VERSION=${1:-"latest"}
DOCKER_USERNAME=${DOCKER_USERNAME:-""}

# 颜色输出
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== 旅行地图应用 Docker 构建脚本 ===${NC}\n"

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo -e "${YELLOW}错误: 未找到Docker，请先安装Docker${NC}"
    exit 1
fi

# 构建镜像
echo -e "${GREEN}[1/3] 构建Docker镜像...${NC}"
docker build -t ${IMAGE_NAME}:${VERSION} .
echo -e "${GREEN}✓ 镜像构建完成: ${IMAGE_NAME}:${VERSION}${NC}\n"

# 如果提供了Docker用户名，则标记并推送
if [ -n "$DOCKER_USERNAME" ]; then
    echo -e "${GREEN}[2/3] 标记镜像...${NC}"
    docker tag ${IMAGE_NAME}:${VERSION} ${DOCKER_USERNAME}/${IMAGE_NAME}:${VERSION}
    docker tag ${IMAGE_NAME}:${VERSION} ${DOCKER_USERNAME}/${IMAGE_NAME}:latest
    echo -e "${GREEN}✓ 镜像标记完成${NC}\n"
    
    echo -e "${GREEN}[3/3] 推送镜像到Docker Hub...${NC}"
    echo -e "${YELLOW}提示: 如果未登录，请先运行: docker login${NC}\n"
    
    read -p "是否现在推送镜像? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker push ${DOCKER_USERNAME}/${IMAGE_NAME}:${VERSION}
        docker push ${DOCKER_USERNAME}/${IMAGE_NAME}:latest
        echo -e "${GREEN}✓ 镜像推送完成${NC}\n"
        echo -e "${BLUE}镜像地址:${NC}"
        echo -e "  ${DOCKER_USERNAME}/${IMAGE_NAME}:${VERSION}"
        echo -e "  ${DOCKER_USERNAME}/${IMAGE_NAME}:latest"
    else
        echo -e "${YELLOW}跳过推送，你可以稍后手动推送:${NC}"
        echo -e "  docker push ${DOCKER_USERNAME}/${IMAGE_NAME}:${VERSION}"
        echo -e "  docker push ${DOCKER_USERNAME}/${IMAGE_NAME}:latest"
    fi
else
    echo -e "${YELLOW}[2/3] 跳过标记和推送（未设置DOCKER_USERNAME）${NC}"
    echo -e "${YELLOW}提示: 设置环境变量 DOCKER_USERNAME 以自动标记和推送镜像${NC}"
    echo -e "${YELLOW}例如: DOCKER_USERNAME=your-username ./docker-build.sh${NC}\n"
fi

echo -e "\n${BLUE}=== 构建完成 ===${NC}"
echo -e "\n${GREEN}运行容器:${NC}"
echo -e "  docker run -d -p 5000:5000 --name travel-map ${IMAGE_NAME}:${VERSION}"
echo -e "\n${GREEN}或使用Docker Compose:${NC}"
echo -e "  docker-compose up -d"

