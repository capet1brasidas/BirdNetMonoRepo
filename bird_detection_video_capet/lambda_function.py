# Lambda S3 video event handler
import boto3
import os
from datetime import datetime

from video_detection import video_prediction




def handler(event, context):
    s3 = boto3.client('s3')
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']

    # Assume only .mp4 files are handled
    if not key.endswith('.mp4'):
        print("Not a video file, skipping.")
        return

    file_name = os.path.basename(key)
    local_input_path = f"/tmp/{file_name}"
    output_name = f"{file_name.replace('.mp4', '')}_tagged.mp4"
    local_output_path = f"/tmp/{output_name}"
    output_key = f"tageds/{output_name}"

    try:
        # Download from S3
        s3.download_file(bucket, key, local_input_path)
        print(f"Downloaded {key} from S3 to {local_input_path}")

        # Run prediction
        video_prediction(video_path=local_input_path,
                         result_filename=output_name,
                         save_dir="/tmp",
                         bucket_name = bucket)

        # Upload result
        s3.upload_file(local_output_path, bucket, output_key)
        print(f"Uploaded tagged video to {output_key}")

        return {
            "statusCode": 200,
            "body": {
                "input_video": key,
                "tagged_video": output_key
            }
        }

    except Exception as e:
        print(f"Error processing video: {e}")
        raise