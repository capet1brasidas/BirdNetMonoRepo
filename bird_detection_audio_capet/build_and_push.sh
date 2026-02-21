#!/bin/bash


# 构建镜像
echo "🛠️ 构建 Docker 镜像中..."
docker build -t bird_detection_audio .

# 标记镜像
echo "🏷️ 打标签..."
docker tag bird_detection_audio:latest 766932388212.dkr.ecr.ap-southeast-2.amazonaws.com/bird_detection_audio:latest
# 登录 ECR
echo "🔐 登录 Amazon ECR..."
aws ecr get-login-password --region ap-southeast-2 | docker login --username AWS --password-stdin 766932388212.dkr.ecr.ap-southeast-2.amazonaws.com

# 推送镜像
echo "📤 推送到 ECR..."
docker push 766932388212.dkr.ecr.ap-southeast-2.amazonaws.com/bird_detection_audio:latest

echo "✅ 镜像推送完成：${ECR_REPO}:${TAG}"