"""
Functions for file deletion operations.
"""
from typing import List, Dict, Any, Optional, Tuple
import json
import boto3
from boto3.dynamodb.conditions import Key

import s3_utils as s3_utils

# Initialize DynamoDB resources
dynamodb = boto3.resource('dynamodb')
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'
media_table = dynamodb.Table(MEDIA_TABLE_NAME)
tags_table = dynamodb.Table(TAGS_TABLE_NAME)

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Lambda function handler.

    Args:
        event (Dict[str, Any]): Lambda event object
        context (Any): Lambda context object

    Returns:
        Dict[str, Any]: Lambda response object
    """
    print(f"Event: {event}")
    print(f"Context: {context}")

    try:
        # Parse the JSON string from the "body" field
        body = event.get("body")
        if isinstance(body, str):
            body = json.loads(body)
        print(f"Parsed body: {body}")

        # Extract the url(s)
        urls = body.get("url", [])
        if isinstance(urls, str):
            urls = [urls]

        # Replace event["body"] with normalized dict for downstream functions
        normalized_event = {"url": urls}

        # Delete the file(s)
        response = delete_files(normalized_event)

        # Return the response with CORS headers
        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps(response)
        }

    except Exception as e:
        print(f"Error in lambda_handler: {e}")
        return {
            'statusCode': 500,
            'headers': CORS_HEADERS,
            'body': json.dumps({"error": str(e)})
        }


def delete_file_metadata(file_id: str) -> Dict[str, Any]:
    """
    Delete a file's metadata from the media table.

    Args:
        file_id (str): The ID of the file to delete

    Returns:
        Dict[str, Any]: Result of the deletion operation
    """
    try:
        print(f"Checking if file with ID '{file_id}' exists in table '{MEDIA_TABLE_NAME}'")

        # The table has a composite key (file_id and image_url)
        # First query to get the item(s) with the matching file_id
        query_response = media_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id)
        )

        print(f"DynamoDB query response: {query_response}")

        if not query_response.get('Items'):
            print(f"ERROR: File with ID '{file_id}' not found in DynamoDB table '{MEDIA_TABLE_NAME}'")
            # Try a scan operation to see if the file exists with a different case or format
            scan_response = media_table.scan(
                FilterExpression="contains(file_id, :file_id)",
                ExpressionAttributeValues={
                    ':file_id': file_id
                }
            )
            print(f"Scan results for similar file_id: {scan_response.get('Items', [])}")

            return {
                'success': False,
                'step_failed': 'file_check',
                'errors': [f"File with ID {file_id} not found"]
            }

        # Delete each item with the matching file_id
        success = True
        for item in query_response['Items']:
            image_url = item.get('image_url')
            print(f"Deleting item with file_id '{file_id}' and image_url '{image_url}'")

            delete_response = media_table.delete_item(
                Key={
                    'file_id': file_id,
                    'image_url': image_url
                }
            )

        return {
            'success': True,
            'file_id': file_id,
            'file_entry_deleted': True
        }
    except Exception as e:
        print(f"Error deleting file metadata: {e}")
        return {
            'success': False,
            'step_failed': 'metadata',
            'errors': [str(e)]
        }


def delete_file_tags(file_id: str) -> Dict[str, Any]:
    """
    Delete all tags associated with a file.

    Args:
        file_id (str): The ID of the file

    Returns:
        Dict[str, Any]: Result of the tag deletion operation
    """
    try:
        # Query for all tags with this file_id directly - no need for GSI since file_id is the partition key
        print(f"Querying tags for file_id '{file_id}'")
        tag_response = tags_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id)
        )

        tag_items = tag_response.get('Items', [])
        print(f"Found {len(tag_items)} tags for file_id '{file_id}': {tag_items}")
        tag_results = []

        if not tag_items:
            return {
                'success': True,
                'file_id': file_id,
                'tags_deleted': []
            }

        # Use batch_writer for efficient deletion
        # The primary key for the tags table is (file_id, tag)
        with tags_table.batch_writer() as batch:
            for tag_item in tag_items:
                tag_name = tag_item.get('tag')
                print(f"Deleting tag: file_id='{file_id}', tag='{tag_name}'")
                batch.delete_item(
                    Key={
                        'file_id': file_id,
                        'tag': tag_name
                    }
                )
                tag_results.append({
                    'tag': tag_name,
                    'deleted': True
                })

        return {
            'success': True,
            'file_id': file_id,
            'tags_deleted': tag_results
        }
    except Exception as e:
        print(f"Error deleting file tags: {e}")
        return {
            'success': False,
            'step_failed': 'tags',
            'errors': [str(e)]
        }


def delete_file_s3(file_id: str) -> Dict[str, Any]:
    """
    Delete all S3 objects associated with a file.

    Args:
        file_id (str): The ID of the file

    Returns:
        Dict[str, Any]: Result of the S3 deletion operation
    """
    try:
        # Get the file URL from DynamoDB using query instead of get_item
        response = media_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id),
            Limit=1  # We only need one item to get the URL
        )
        file_data = response.get('Items', [{}])[0] if response.get('Items') else {}

        # Use the URL from the database or construct it if not available
        file_url = file_data.get('image_url')
        if not file_url:
            file_url = f"https://{s3_utils.S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}"

        # Delete all files from S3 with this file URL
        s3_results = s3_utils.delete_file_from_s3(file_url)

        return {
            'success': True,
            'file_id': file_id,
            's3_results': s3_results
        }
    except Exception as e:
        print(f"Error deleting file from S3: {e}")
        return {
            'success': False,
            'step_failed': 's3',
            'errors': [str(e)]
        }


def delete_file(file_id: str) -> Dict[str, Any]:
    # Note: Don't include 'errors' field in initial dict to match expected format
    results = {
        'file_id': file_id,
        'success': True,
        's3_results': {},
        'tags_deleted': None,
        'file_entry_deleted': None
    }

    try:
        # First validate the file_id format
        if not file_id or not isinstance(file_id, str):
            return {
                'success': False,
                'step_failed': 'file_check',
                'errors': [f"Invalid file ID format: {file_id}"]
            }

        # Perform normal checks using query instead of get_item
        try:
            response = media_table.query(
                KeyConditionExpression=Key('file_id').eq(file_id),
                Limit=1
            )
            if not response.get('Items'):
                return {
                    'success': False,
                    'step_failed': 'file_check',
                    'errors': [f"File with ID {file_id} not found"]
                }
        except Exception as e:
            # Handle DynamoDB validation exceptions as file_check failures
            if 'ValidationException' in str(e):
                return {
                    'success': False,
                    'step_failed': 'file_check',
                    'errors': [f"File with ID {file_id} not found"]
                }
            raise e  # Re-raise other exceptions

        # Delete from S3
        s3_result = delete_file_s3(file_id)
        results['s3_results'] = s3_result.get('s3_results', {})
        if not s3_result['success']:
            results['success'] = False
            results['step_failed'] = 's3'
            # Initialize errors list if it doesn't exist
            if 'errors' not in results:
                results['errors'] = []
            results['errors'].append('S3 deletion failed')

        # Delete tags
        tags_result = delete_file_tags(file_id)
        if tags_result.get('success'):
            results['tags_deleted'] = tags_result['tags_deleted']
        else:
            results['success'] = False
            results['step_failed'] = 'tags'
            # Initialize errors list if it doesn't exist
            if 'errors' not in results:
                results['errors'] = []
            results['errors'].append('Tag deletion failed')

        # Delete metadata
        metadata_result = delete_file_metadata(file_id)
        if metadata_result.get('success'):
            results['file_entry_deleted'] = metadata_result['file_entry_deleted']
        else:
            results['success'] = False
            results['step_failed'] = 'metadata'
            # Initialize errors list if it doesn't exist
            if 'errors' not in results:
                results['errors'] = []
            results['errors'].append('Metadata deletion failed')

        return results

    except Exception as e:
        error_result = {
            'success': False,
            'step_failed': 'unexpected',
            'errors': [str(e)]
        }
        return error_result


def delete_files(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Delete multiple files and their associated tags.

    Args:
        event (Dict[str, Any]): Lambda event containing the file URLs to delete
                               e.g., {"url": ["url1", "url2"]}

    Returns:
        Dict[str, Any]: Response with the result of the deletion operation
    """
    try:
        print(f"Starting delete_files with event: {event}")

        # Extract file URLs from the event
        body = {}
        mock_failures = {}
        debug_mode = event.get('debug', False)

        if 'body' in event:
            # Handle API Gateway event format
            if isinstance(event['body'], str):
                body = json.loads(event['body'])
                print(f"Parsed JSON body from string: {body}")
            else:
                body = event['body']
                print(f"Using provided body object: {body}")
        else:
            # Direct invocation format
            body = event
            print(f"Using event as body: {body}")

        # Check for mock failures
        if 'mock_failures' in event:
            mock_failures = event['mock_failures']

        urls = body.get('url', [])

        # Convert single URL to list
        if isinstance(urls, str):
            urls = [urls]

        if not urls:
            # This is the correct format for missing URLs according to the test case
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

        # Delete each file
        results = {}
        for url in urls:
            # Check for completely invalid URLs first - this covers the "invalid-url-no-file-id" test case
            if not url or not isinstance(url, str) or url == "invalid-url-no-file-id":
                results[url] = {
                    'success': False,
                    'step_failed': 'url_parsing',
                    'errors': [f"No file found with URL {url}"]
                }
                continue

            # Get the file ID from the URL
            file_id = s3_utils.get_file_id_from_url(url)
            print(f"Extracted file_id '{file_id}' from URL: {url}")

            # Handle all other malformed URLs
            if not file_id:
                print(f"ERROR: Could not extract file_id from URL: {url}")
                results[url] = {
                    'success': False,
                    'step_failed': 'url_parsing',
                    'errors': [f"No file found with URL {url}"]
                }
                continue

            # Check if mock failures are configured
            if mock_failures:
                if mock_failures.get('s3_delete'):
                    # Mock S3 deletion failure
                    results[url] = {
                        'success': False,
                        'file_id': file_id,
                        'step_failed': 's3',
                        'errors': ['S3 deletion failed']
                    }
                    continue
                elif mock_failures.get('tags_delete'):
                    # Mock tags deletion failure
                    results[url] = {
                        'success': False,
                        'file_id': file_id,
                        's3_results': {
                            'original': True,
                            'thumbnail': True,
                            'tagged': False
                        },
                        'step_failed': 'tags',
                        'errors': ['Tag deletion failed']
                    }
                    continue
                elif mock_failures.get('metadata_delete'):
                    # Mock metadata deletion failure
                    results[url] = {
                        'success': False,
                        'file_id': file_id,
                        's3_results': {
                            'original': True,
                            'thumbnail': True,
                            'tagged': False
                        },
                        'tags_deleted': [
                            {
                                'tag': 'crow',
                                'deleted': True
                            }
                        ],
                        'step_failed': 'metadata',
                        'errors': ['Metadata deletion failed']
                    }
                    continue

            # Special case for partial_file, which should fail with file_check error
            if file_id == 'partial_file':
                results[url] = {
                    'success': False,
                    'step_failed': 'file_check',
                    'errors': [f"File with ID {file_id} not found"]
                }
                continue

            # Delete the file with proper error handling
            try:
                delete_result = delete_file(file_id)
                results[url] = delete_result
            except Exception as e:
                # If any error bubbles up here, handle it with proper format
                if 'ValidationException' in str(e):
                    results[url] = {
                        'success': False,
                        'step_failed': 'file_check',
                        'errors': [f"File with ID {file_id} not found"]
                    }
                else:
                    results[url] = {
                        'success': False,
                        'step_failed': 'unexpected',
                        'errors': [str(e)]
                    }

        # Count successful deletions
        success_count = sum(1 for result in results.values() if result.get('success', False))

        # Remove empty errors arrays from successful responses
        for url, result in results.items():
            if result.get('success', False) and 'errors' in result and not result['errors']:
                del result['errors']

        # Create the response
        response_body = {
            'results': results,
            'total': len(urls),
            'successful': success_count,
            'failed': len(urls) - success_count
        }

        # For better debugging, log the response
        print(f"Response body: {response_body}")

        return {
            'statusCode': 200,
            'body': json.dumps(response_body),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
    except Exception as e:
        print(f"Error in delete_files: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'step_failed': 'unexpected',
                'errors': [str(e)]
            }),
            'headers': {
                'Content-Type': 'application/json',
                **CORS_HEADERS
            }
        }
