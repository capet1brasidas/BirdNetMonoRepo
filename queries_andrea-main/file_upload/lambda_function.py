import boto3
import datetime
import os
from urllib.parse import unquote_plus
from PIL import Image
import io
import logging

# Set up logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Initialize client
s3_client = boto3.client('s3')

THUMBNAIL_SIZE = (100, 100)
JPEG_QUALITY = 80

def lambda_handler(event, context):
    try:
        # Get the first record from the event
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        object_key = unquote_plus(record['s3']['object']['key'])

        # Skip if this is already a thumbnail
        if 'thumbnails/' in object_key:
            logger.info(f'Skipping thumbnail generation for existing thumbnail: {object_key}')
            return {
                'statusCode': 200,
                'body': 'Skipped thumbnail generation for existing thumbnail'
            }

        # Skip if this is not in the originals directory
        if not object_key.startswith('originals/'):
            logger.info(f'Skipping file not in originals directory: {object_key}')
            return {
                'statusCode': 200,
                'body': 'Skipped file not in originals directory'
            }

        # Extract filename from originals/ directory
        file_name = object_key[len('originals/'):]

        # Get original image from S3
        logger.info(f'Processing original file: {object_key}')
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        image_data = response['Body'].read()

        # Open image using PIL
        image = Image.open(io.BytesIO(image_data))

        # Resize and convert to JPEG format
        thumbnail = image.resize(THUMBNAIL_SIZE, Image.LANCZOS)
        thumbnail_io = io.BytesIO()
        thumbnail.save(thumbnail_io, format='JPEG', quality=JPEG_QUALITY)

        # Create thumbnail key (without multiple _thumbnail suffixes)
        name, ext = os.path.splitext(file_name)
        # Remove any existing _thumbnail suffixes
        name = name.split('_thumbnail')[0]
        thumbnail_key = f'thumbnails/{name}_thumbnail{ext}'

        logger.info(f'Generating thumbnail: {thumbnail_key}')

        # Save thumbnail back to S3
        s3_client.put_object(
            Bucket=bucket_name,
            Key=thumbnail_key,
            Body=thumbnail_io.getvalue(),
            ContentType='image/jpeg'
        )

        logger.info(f'Thumbnail generated successfully: {thumbnail_key}')

        try:
            # Write to DynamoDB record
            dynamodb = boto3.resource('dynamodb')
            table = dynamodb.Table('birdtag-medias')

            original_file_url = f'https://{bucket_name}.s3.amazonaws.com/{object_key}'
            thumbnail_file_url = f'https://{bucket_name}.s3.amazonaws.com/{thumbnail_key}'
            upload_time = datetime.datetime.utcnow().isoformat()

            # Determine media type from file extension
            _, file_extension = os.path.splitext(file_name)
            media_type = 'image/jpeg' if file_extension.lower() in ['.jpg', '.jpeg'] else \
                        'image/png' if file_extension.lower() == '.png' else \
                        'image/gif' if file_extension.lower() == '.gif' else 'unknown'

            table.put_item(
                Item={
                    'file_id': name,  # Use clean name without _thumbnail
                    'thumbnail_url': thumbnail_file_url,
                    'image_url': original_file_url,
                    'media_type': media_type,
                    'upload_time': upload_time,
                    'upload_by': 'system'
                }
            )
            logger.info(f'DynamoDB record created for: {name}')

        except Exception as db_error:
            logger.error(f'Failed to create DynamoDB record: {str(db_error)}')
            # Don't fail the whole function if DB update fails
            # The thumbnail was still created successfully
            return {
                'statusCode': 200,
                'body': 'Thumbnail created but failed to update database'
            }

        return {
            'statusCode': 200,
            'body': 'Thumbnail generated and database updated successfully'
        }

    except Exception as e:
        logger.error(f'Failed to generate thumbnail: {str(e)}')
        return {
            'statusCode': 500,
            'body': f'Failed to generate thumbnail: {str(e)}'
        }
