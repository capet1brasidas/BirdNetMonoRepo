from typing import Dict, Any, List, Optional
import s3_utils
import json
from tag_operations import add_tags, remove_tags, CORS_HEADERS

def lambda_handler(event: Dict[str, Any], context=None) -> Dict[str, Any]:
    """
    Update tags for files based on the operation (add or remove).
    
    Args:
        event (Dict[str, Any]): Lambda event containing the file URLs, operation, and tags
                               e.g., {"url": [...], "operation": 1, "tags": ["crow,1", "pigeon,2"]}
        context: Lambda context object (optional)
    
    Returns:
        Dict[str, Any]: Response with the result of the operation
    """
    try:
        # Extract parameters from the event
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
        
        # Handle both list and string inputs for URL
        if isinstance(body, dict):
            urls = body.get('url', [])
            operation = body.get('operation')
            tags = body.get('tags', [])
        elif isinstance(body, list):
            urls = []
            operation = None
            tags = body
        else:
            urls = []
            operation = None
            tags = []
        
        # Convert single URL to list
        if isinstance(urls, str):
            urls = [urls]
        
        if not urls:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'URLs are required'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        # Handle missing operation parameter
        if operation is None:
            error_response = {
                'statusCode': 400,
                'body': json.dumps({
                    'results': {
                        url: {
                            'success': False,
                            'error': 'Missing required parameter: operation'
                        } for url in urls
                    },
                    'all_success': False
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
            return error_response
        
        # Handle invalid operation value
        if operation not in [0, 1]:
            error_response = {
                'statusCode': 400,
                'body': json.dumps({
                    'results': {
                        url: {
                            'success': False,
                            'error': 'Invalid operation (must be 1 for add, 0 for remove)'
                        } for url in urls
                    },
                    'all_success': False
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
            return error_response
        
        if not tags:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'error': 'Tags are required'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    **CORS_HEADERS
                }
            }
        
        # Process each URL
        results = {}
        for url in urls:
            # Get the file ID from the URL
            file_id = s3_utils.get_file_id_from_url(url)
            
            if not file_id:
                results[url] = {
                    'success': False,
                    'error': f"No file found with URL {url}"
                }
                continue
            
            # Perform the operation
            if operation == 1:
                result = add_tags(file_id, tags)
                if result['success']:
                    results[url] = {
                        'success': True,
                        'file_id': file_id,
                        'results': result['results']
                    }
                else:
                    results[url] = {
                        'success': False,
                        'error': result['error']
                    }
            elif operation == 0:
                result = remove_tags(file_id, tags)
                if result['success']:
                    results[url] = {
                        'success': True,
                        'file_id': file_id,
                        'results': result['results']
                    }
                else:
                    results[url] = {
                        'success': False,
                        'error': result['error']
                    }
            
        # Check if all operations were successful
        all_success = all(result.get('success', False) for result in results.values())
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'results': results,
                'all_success': all_success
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
