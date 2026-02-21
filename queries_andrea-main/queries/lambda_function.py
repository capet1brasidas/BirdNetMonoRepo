"""
Main Lambda function handler for the query API.
"""
import json
from typing import Dict, Any
from decimal import Decimal

# Define standard CORS headers
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}

# Import all handler modules
import module.query_by_tags as query_by_tags
import module.tag_operations as tag_operations
import module.file_operations as file_operations
import module.delet_file as delet_file

def parse_event_body(event):
    """Parse the event body if it's a string."""
    if 'body' in event:
        if isinstance(event['body'], str):
            try:
                event['body'] = json.loads(event['body'])
            except json.JSONDecodeError:
                # If body is not valid JSON, keep it as is
                pass
    return event

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main Lambda handler function that routes requests to the appropriate handler.
    
    Args:
        event (Dict[str, Any]): The Lambda event
        context (Any): The Lambda context
    
    Returns:
        Dict[str, Any]: The response from the handler
    """
    try:
        # Handle OPTIONS request for CORS preflight
        if event.get('httpMethod') == 'OPTIONS':
            return {
                "statusCode": 200,
                "headers": CORS_HEADERS
            }
            
        # Log the event for debugging
        print("Received event:", json.dumps(event, default=str))
        
        # Parse event body if it's a string
        event = parse_event_body(event)
        
        # Extract the route from the event
        route = None
        
        # Check if the event is from API Gateway
        if 'requestContext' in event and 'path' in event.get('requestContext', {}):
            route = event['requestContext']['path']
        elif 'requestContext' in event and 'resourcePath' in event.get('requestContext', {}):
            route = event['requestContext']['resourcePath']
        elif 'resource' in event:
            route = event['resource']
        elif 'path' in event:
            route = event['path']
        elif 'route' in event:
            # Direct invocation with route specified
            route = event['route']
        
        # API Gateway request with isBase64Encoded flag is likely a file upload
        if 'isBase64Encoded' in event and event.get('isBase64Encoded'):
            return query_by_file.query_by_submitted_file(event)
        
        # If the event has a body, determine what operation to perform based on the body
        if 'body' in event and isinstance(event['body'], dict):
            body = event['body']
            
            # First check for specific operation indicators
            if 'operation' in body and 'url' in body and 'tags' in body:
                return tag_operations.update_tags(event)
            elif 'url' in body and 'operation' not in body:
                return delet_file.delete_files(event)
            elif 'thumbnail_url' in body:
                return file_operations.get_full_size_from_thumbnail(event)
            elif 'file' in body:
                return query_by_file.query_by_submitted_file(event)
            # If body is a tag count dictionary
            elif isinstance(body, dict) and not any(key in ['url', 'file', 'thumbnail_url', 'operation'] for key in body):
                return query_by_tags.query_by_tags_and_counts(event)
            
        # If body is a list, it's likely a tag-only query
        if 'body' in event and isinstance(event['body'], list):
            return query_by_tags.query_by_tags_only(event)
            
        # If the event itself is a list, it's a direct invocation for tag-only query
        if isinstance(event, list):
            return query_by_tags.query_by_tags_only(event)
        
        # Direct invocation with specific keys
        if 'file_ids' in event or ('url' in event and 'operation' not in event):
            return delet_file.delete_files(event)
        elif 'url' in event and 'operation' in event and 'tags' in event:
            return tag_operations.update_tags(event)
        elif 'thumbnail_url' in event:
            return file_operations.get_full_size_from_thumbnail(event)
        elif 'file' in event:
            return query_by_file.query_by_submitted_file(event)
        elif isinstance(event, dict) and all(isinstance(v, (int, str)) for v in event.values()) and not any(key in ['body', 'headers', 'requestContext'] for key in event):
            return query_by_tags.query_by_tags_and_counts(event)
        
        # If we have a route, use it to determine the handler
        if route:
            if route == '/search-by-tags' or route == '/api/search-by-tags':
                return query_by_tags.query_by_tags_and_counts(event)
            elif route == '/search-by-species' or route == '/api/search-by-species':
                return query_by_tags.query_by_tags_only(event)
            elif route == '/get-full-url' or route == '/api/get-full-url':
                return file_operations.get_full_size_from_thumbnail(event)
            elif route == '/file-match-tags' or route == '/api/file-match-tags':
                return query_by_file.query_by_submitted_file(event)
            elif route == '/edit-tags' or route == '/api/edit-tags':
                return tag_operations.update_tags(event)
            elif route == '/delete-files' or route == '/api/delete-files':
                return delet_file.delete_files(event)
        
        # If we've reached here, default to query by tags
        if 'body' in event and isinstance(event['body'], dict):
            return query_by_tags.query_by_tags_and_counts(event)
        else:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': "Unable to determine operation from request"
                }, default=str),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
    except Exception as e:
        print(f"Error in lambda_handler: {e}")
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
