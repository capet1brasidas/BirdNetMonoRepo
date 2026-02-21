import boto3
import datetime
import os
from urllib.parse import unquote_plus
from PIL import Image
import io

# 初始化客户端
s3_client = boto3.client('s3')
DYNAMODB_TABLE = "birdtag-medias"

THUMBNAIL_SIZE = (100, 100)
JPEG_QUALITY = 80

def lambda_handler(event, context):

    try:
        record = event['Records'][0]
        # Check if the event is coming from SNS and parse the message
        if 'Sns' in record:
            import json
            message = json.loads(record['Sns']['Message'])
            record = message['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        object_key = unquote_plus(record['s3']['object']['key'])

        # 假设原始文件都保存在 original/ 目录下，我们从中提取文件名
        prefix_to_remove = 'original/'
        if object_key.startswith(prefix_to_remove):
            file_name = object_key[len(prefix_to_remove):]
        else:
            # 如果没有前缀，也可以根据业务逻辑做其他处理
            file_name = os.path.basename(object_key)

        # 从 S3 获取原始图片
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        image_data = response['Body'].read()

        # 使用 PIL 打开图像
        image = Image.open(io.BytesIO(image_data))

        # 调整大小并转换为 JPEG 格式
        thumbnail = image.resize(THUMBNAIL_SIZE,  Image.LANCZOS)
        thumbnail_io = io.BytesIO()
        thumbnail.save(thumbnail_io, format='JPEG',  quality=JPEG_QUALITY)

        # 构造新的缩略图键（不再包含 original/）
        name, ext = os.path.splitext(file_name)
        thumbnail_file_name = f'{name}_thumbnail{ext}'
        thumbnail_key = f'thumbnails/{thumbnail_file_name}'

        # 将缩略图保存回 S3
        s3_client.put_object(
            Bucket=bucket_name,
            Key=thumbnail_key,
            Body=thumbnail_io.getvalue(),
            ContentType='image/jpeg'
        )

        print(f'缩略图已生成：{object_key} ->  {thumbnail_key}')
        # 写入 DynamoDB 映射记录
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(DYNAMODB_TABLE)

        original_file_url = f'https://{bucket_name}.s3.amazonaws.com/{object_key}'
        thumbnail_file_url = f'https://{bucket_name}.s3.amazonaws.com/{thumbnail_key}'
        upload_time = datetime.datetime.utcnow().isoformat()

        table.put_item(
            Item={
                'file_id': object_key,
                'image_url': original_file_url,
                'thumbnailurl': thumbnail_file_url,
                'media_type': 'image/jpeg',
            }
        )
        return {
            'statusCode': 200,
            'body': '缩略图生成成功'
        }

    except Exception as e:
        print(f'生成缩略图失败: {e}')
        return {
            'statusCode': 500,
            'body': '生成缩略图失败'
        }
