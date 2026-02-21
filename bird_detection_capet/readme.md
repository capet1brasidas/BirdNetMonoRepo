部署流程：
首先跑这两个命令

```shell
mkdir -p ~/.aws
nano ~/.aws/credentials
```

credentials里放这个东西（根据你的aws账户）：
![img.png](img.png)

把这个蓝框中内容全部复制进去

然后在这个文件夹中跑：

```shell
chmod +x build_and_push.sh
./build_and_push.sh
```

然后进lambda部署函数，选择容器映像创建，image选你刚才push的那个
# 设置变量（根据你自己的 repo 修改）
ECR_REPO="654654293186.dkr.ecr.us-east-1.amazonaws.com/bird_detection_container"
IMAGE_NAME="bird-lambda"
TAG="latest"

这几个变量需要调整成你aws中的设置




