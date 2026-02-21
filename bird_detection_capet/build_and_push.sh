#!/bin/bash

# 设置变量（根据你自己的 repo 修改）
ECR_REPO="654654293186.dkr.ecr.us-east-1.amazonaws.com/bird_detection_container"
IMAGE_NAME="bird-lambda"
TAG="latest"

# 构建镜像
echo "🛠️ 构建 Docker 镜像中..."
docker build -t ${IMAGE_NAME} .

# 标记镜像
echo "🏷️ 打标签..."
docker tag ${IMAGE_NAME}:${TAG} ${ECR_REPO}:${TAG}

# 登录 ECR
echo "🔐 登录 Amazon ECR..."
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${ECR_REPO}

# 推送镜像
echo "📤 推送到 ECR..."
docker push ${ECR_REPO}:${TAG}

echo "✅ 镜像推送完成：${ECR_REPO}:${TAG}"