"""
Functions for querying files by tags and counts.
"""
from typing import List, Dict, Any, Optional
import json
from decimal import Decimal

import storeage_utils.dynamo_utils as dynamo_utils
import storeage_utils.s3_utils as s3_utils
from lambda_function import CORS_HEADERS

def query_by_tags_and_counts(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Query files that match ALL specified tags with their respective counts.
    
    Args:
        event (Dict[str, Any]): Lambda event containing the tag counts
                               e.g., {"pigeon": 2, "crow": 1}
    
    Returns:
        Dict[str, Any]: Response with matching file URLs
    """
    try:
        # Extract tag counts from the event
        tag_counts = {}
        
        # Handle API Gateway event format
        if 'body' in event:
            body = event['body']
            # Convert string body to dict if needed
            if isinstance(body, str):
                body = json.loads(body)
            # If body is a dict, use it as tag counts
            if isinstance(body, dict):
                for k, v in body.items():
                    try:
                        tag_counts[k] = int(v)
                    except (ValueError, TypeError):
                        continue
            # If body is a list, treat as tags without counts
            elif isinstance(body, list):
                return query_by_tags_only(event)
        # Check if this is a GET request with query parameters
        elif 'queryStringParameters' in event and event.get('queryStringParameters'):
            params = event['queryStringParameters']
            i = 1
            while f'tag{i}' in params:
                tag = params.get(f'tag{i}')
                try:
                    count = int(params.get(f'count{i}', '1'))
                    tag_counts[tag] = count
                except (ValueError, TypeError):
                    continue
                i += 1
        else:
            # Direct invocation format
            if isinstance(event, dict):
                for k, v in event.items():
                    try:
                        tag_counts[k] = int(v)
                    except (ValueError, TypeError):
                        continue
            elif isinstance(event, list):
                return query_by_tags_only({'body': event})
        
        # Query DynamoDB for files matching ALL tag conditions
        files = dynamo_utils.query_by_tags_with_counts(tag_counts)
        
        # Format the file information for response
        links = []
        for file in files:
            if file:
                # Get file details from media table
                file_details = dynamo_utils.get_file_by_id(file.get('file_id'))
                if file_details:
                    links.append({
                        'file_id': file_details.get('file_id'),
                        'image_url': file_details.get('image_url'),
                        'thumbnail_url': file_details.get('thumbnail_url'),
                        'media_type': file_details.get('media_type'),
                        'upload_time': file_details.get('upload_time')
                    })
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'links': links,
                'count': len(links)
            }, default=str),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
    except Exception as e:
        print(f"Error in query_by_tags_and_counts: {e}")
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

def query_by_tags_only(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Query files that match ANY of the specified tags (no count requirements).
    
    Args:
        event (Dict[str, Any]): Lambda event containing the tags
                               e.g., ["pigeon", "crow"]
    
    Returns:
        Dict[str, Any]: Response with matching file URLs
    """
    try:
        # Extract tags from the event
        tags = []
        
        # Handle API Gateway event format
        if 'body' in event:
            body = event['body']
            # Convert string body to list if needed
            if isinstance(body, str):
                body = json.loads(body)
            if isinstance(body, list):
                tags = body
            elif isinstance(body, str):
                tags = [body]
        # Check if this is a GET request with query parameters
        elif 'queryStringParameters' in event and event.get('queryStringParameters'):
            params = event['queryStringParameters']
            i = 1
            while f'tag{i}' in params:
                tag = params.get(f'tag{i}')
                tags.append(tag)
                i += 1
        else:
            # Direct invocation format
            if isinstance(event, list):
                tags = event
            elif isinstance(event, str):
                tags = [event]
        
        # Query DynamoDB for files matching ANY tag condition
        files = dynamo_utils.query_by_tags_any(tags)
        
        # Format the file information for response
        links = []
        for file in files:
            if file:
                # Get file details from media table
                file_details = dynamo_utils.get_file_by_id(file.get('file_id'))
                if file_details:
                    links.append({
                        'file_id': file_details.get('file_id'),
                        'image_url': file_details.get('image_url'),
                        'thumbnail_url': file_details.get('thumbnail_url'),
                        'media_type': file_details.get('media_type'),
                        'upload_time': file_details.get('upload_time')
                    })
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'links': links,
                'count': len(links)
            }, default=str),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
    except Exception as e:
        print(f"Error in query_by_tags_only: {e}")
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
