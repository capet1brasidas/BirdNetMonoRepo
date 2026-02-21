"""
Functions for file operations such as deletion and URL mapping.
"""
from typing import List, Dict, Any, Optional
import json
import boto3
from boto3.dynamodb.conditions import Key
from decimal import Decimal

import storeage_utils.s3_utils as s3_utils
from lambda_function import CORS_HEADERS

# Initialize DynamoDB resources
dynamodb = boto3.resource('dynamodb')
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'
media_table = dynamodb.Table(MEDIA_TABLE_NAME)
tags_table = dynamodb.Table(TAGS_TABLE_NAME)

def get_full_size_from_thumbnail(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get the full-size image URL from a thumbnail URL.
    
    Args:
        event (Dict[str, Any]): Lambda event containing the thumbnail URL
                               e.g., {"thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/image_thumb.jpg"}
    
    Returns:
        Dict[str, Any]: Response with the full-size image URL
    """
    try:
        # Extract thumbnail URL from the event
        body = {}
        if 'body' in event:
            # Handle API Gateway event format
            if isinstance(event['body'], str):
                body = json.loads(event['body'])
            else:
                body = event['body']
        else:
            # Direct invocation format
            body = event
        
        thumbnail_url = body.get('thumbnail_url')
        
        if not thumbnail_url:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Thumbnail URL is required'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        # Extract file ID from the thumbnail URL
        file_id = s3_utils.get_file_id_from_url(thumbnail_url)
        
        if not file_id:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'error': 'Could not extract file ID from the thumbnail URL'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        # Get the original URL from S3
        original_url = s3_utils.get_original_url_from_thumbnail(thumbnail_url)
        
        if not original_url:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'error': 'Original file not found for this thumbnail'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        # Query the media table to get additional file information
        image_url = f"https://5225birdtags3-01.s3.amazonaws.com/originals/{file_id}"
        
        # Use query with file_id as partition key and image_url as sort key
        media_response = media_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id) & Key('image_url').eq(image_url)
        )
        items = media_response.get('Items', [])
        
        if not items:
            return {
                'statusCode': 404,
                'body': json.dumps({
                    'error': f"File with ID {file_id} not found"
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        file_item = items[0]
        
        # Query the tags table to get tag information
        tags_response = tags_table.query(
            KeyConditionExpression=Key('tag').eq(tag_name) & Key('file_id').eq(file_id)
        )
        
        # Format tags for response
        tags = []
        for tag_item in tags_response.get('Items', []):
            tags.append({
                'tag': tag_item.get('tag'),
                'count': tag_item.get('count', 0)
            })
        
        # Format response to match expected structure
        response_data = {
            'thumbnail_url': thumbnail_url,
            'image_url': original_url,
            'file_id': file_id,
            'media_type': file_item.get('media_type', s3_utils.get_file_type_from_url(original_url)),
            'upload_time': file_item.get('upload_time'),
            'tags': tags
        }
        
        return {
            'statusCode': 200,
            'body': json.dumps(response_data, default=str),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
    except Exception as e:
        print(f"Error in get_full_size_from_thumbnail: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e)
            }, default=str),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
