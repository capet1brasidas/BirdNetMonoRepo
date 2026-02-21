import os
import sys
import tempfile
import traceback
from datetime import datetime

import boto3

import logging

log = logging.getLogger()
log.setLevel(logging.INFO)

from birdnet_analyzer.analyze import analyze

DYNAMODB_TABLE = "birdtag-tags"
SNS_TOPIC = "arn:aws:sns:ap-southeast-2:766932388212:crow_detection"

def handler(event, context):
    s3 = boto3.client('s3')
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']


   
    # 临时文件路径
    file_name = os.path.basename(key)
    download_path = f"/tmp/{file_name}"

    try:
        s3.download_file(bucket, key, download_path)
    except s3.exceptions.ClientError as e:
        log.info(f"Error downloading file from S3: {e}")
        log.info(f"Failed to download {key} from {bucket}: {e.response['Error']['Message']}")
        return {
            "statusCode": 404,
            "body": f"Failed to download {key} from {bucket}: {e.response['Error']['Message']}"
        }

    os.environ[ 'NUMBA_CACHE_DIR' ] = '/tmp/'

    try:
        result_species = analyze(input = download_path, output = "/tmp")

        log.info(f"Results for {key}")


        if result_species is None:
            return {
                "statusCode": 500,
                "body": "No result generated."
            }
        log.info(f"Results is not null")
        # log.info("result_species", result_species)
        prefix_to_remove = 'originals/'
        file_name = key[len(prefix_to_remove):] if key.startswith(prefix_to_remove) else os.path.basename(
            key)

        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(DYNAMODB_TABLE)
        timestamp = datetime.utcnow().isoformat()
        item = {
            'file_id': file_name,
            'tag': result_species,
            'count': 1
        }
        table.put_item(Item=item)

        if "crow" in result_species.lower():
            sns_client = boto3.client('sns')
            sns_client.publish(
                TopicArn= SNS_TOPIC,
                Subject="Crow Detected",
                Message=f"Crow detected in audio {key} at {timestamp}."
            )

    except Exception as e:
        traceback.print_exc()
        return {
            "statusCode": 500,
            "body": f"Error processing file: {str(e)}"
        }