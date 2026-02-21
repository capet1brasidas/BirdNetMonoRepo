# 构建镜像
docker build -t bird-lambda .

# 登录 ECR
aws ecr get-login-password | docker login --username AWS --password-stdin <account-id>.dkr.ecr.<region>.amazonaws.com

# 创建 ECR 仓库
aws ecr create-repository --repository-name bird-lambda

# 打 tag 并 push
docker tag bird-lambda:latest <account-id>.dkr.ecr.<region>.amazonaws.com/bird-lambda:latest
docker push <account-id>.dkr.ecr.<region>.amazonaws.com/bird-lambda:latest

# 创建 Lambda
aws lambda create-function \
  --function-name bird-lambda \
  --package-type Image \
  --code ImageUri=<account-id>.dkr.ecr.<region>.amazonaws.com/bird-lambda:latest \
  --role arn:aws:iam::<account-id>:role/your-lambda-execution-role