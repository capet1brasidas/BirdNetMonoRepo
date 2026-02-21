"""
Functions for adding and removing tags from files.
"""
from typing import List, Dict, Any, Optional
from decimal import Decimal
import dynamo_utils

# Define standard CORS headers - moved from lambda_function to avoid circular import
CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}

def parse_tag_string(tag_string: str) -> tuple:
    """
    Parse a tag string into a tag name and count.
    
    Args:
        tag_string (str): String in format "tag,count" (e.g., "crow,1")
    
    Returns:
        tuple: (tag_name, count)
    """
    parts = tag_string.split(',')
    if len(parts) == 2:
        tag, count = parts
        try:
            return (tag, int(count))
        except ValueError:
            return (tag, 1)
    return (tag_string, 1)  # Default to count of 1 if no count provided

def add_tags(file_id: str, tag_list: List[str]) -> Dict[str, Any]:
    """
    Add tags to a file.
    
    Args:
        file_id (str): The ID of the file
        tag_list (List[str]): List of tags in format "tag,count" (e.g., ["crow,1", "pigeon,2"])
    
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Get table references
        media_table, tags_table = dynamo_utils.init_tables()
        
        # Check if the file exists
        items = dynamo_utils.find_file_by_id(file_id)
        
        if not items:
            return {
                'success': False,
                'error': f"File with ID {file_id} not found"
            }
        
        # Process each tag
        results = []
        for tag_string in tag_list:
            tag_name, count = parse_tag_string(tag_string)
            
            # Check if the tag already exists for this file
            items = dynamo_utils.find_tag_by_file_id(tag_name, file_id)
            
            if items:
                tag_item = items[0]
                # Update existing tag count
                current_count = int(tag_item.get('count', 0))
                new_count = current_count + count
                
                update_response = tags_table.update_item(
                    Key={
                        'tag': tag_name,
                        'file_id': file_id
                    },
                    UpdateExpression='SET #count = :count',
                    ExpressionAttributeNames={
                        '#count': 'count'
                    },
                    ExpressionAttributeValues={
                        ':count': str(new_count)  # Store as string to match existing format
                    },
                    ReturnValues='UPDATED_NEW'
                )
                
                results.append({
                    'tag': tag_name,
                    'operation': 'update',
                    'old_count': current_count,
                    'new_count': new_count
                })
            else:
                # Create new tag entry
                put_response = tags_table.put_item(
                    Item={
                        'tag': tag_name,
                        'file_id': file_id,
                        'count': str(count)  # Store as string to match existing format
                    }
                )
                
                results.append({
                    'tag': tag_name,
                    'operation': 'create',
                    'count': count
                })
        
        return {
            'success': True,
            'file_id': file_id,
            'results': results
        }
    except Exception as e:
        print(f"Error adding tags: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def remove_tags(file_id: str, tag_list: List[str]) -> Dict[str, Any]:
    """
    Remove tags from a file.
    
    Args:
        file_id (str): The ID of the file
        tag_list (List[str]): List of tags in format "tag,count" (e.g., ["crow,1", "pigeon,2"])
    
    Returns:
        Dict[str, Any]: Result of the operation
    """
    try:
        # Get table references
        media_table, tags_table = dynamo_utils.init_tables()
        
        # Check if the file exists
        items = dynamo_utils.find_file_by_id(file_id)
        
        if not items:
            return {
                'success': False,
                'error': f"File with ID {file_id} not found"
            }
        
        # Process each tag
        results = []
        for tag_string in tag_list:
            tag_name, count = parse_tag_string(tag_string)
            
            # Check if the tag exists for this file
            items = dynamo_utils.find_tag_by_file_id(tag_name, file_id)
            
            if items:
                tag_item = items[0]
                current_count = int(tag_item.get('count', 0))
                new_count = max(0, current_count - count)
                
                if new_count > 0:
                    # Update tag count
                    update_response = tags_table.update_item(
                        Key={
                            'tag': tag_name,
                            'file_id': file_id
                        },
                        UpdateExpression='SET #count = :count',
                        ExpressionAttributeNames={
                            '#count': 'count'
                        },
                        ExpressionAttributeValues={
                            ':count': str(new_count)  # Store as string to match existing format
                        },
                        ReturnValues='UPDATED_NEW'
                    )
                    
                    results.append({
                        'tag': tag_name,
                        'operation': 'update',
                        'old_count': current_count,
                        'new_count': new_count
                    })
                else:
                    # Delete tag if count becomes 0
                    delete_response = tags_table.delete_item(
                        Key={
                            'tag': tag_name,
                            'file_id': file_id
                        }
                    )
                    
                    results.append({
                        'tag': tag_name,
                        'operation': 'delete',
                        'old_count': current_count
                    })
            else:
                results.append({
                    'tag': tag_name,
                    'operation': 'skip',
                    'reason': 'Tag not found'
                })
        
        return {
            'success': True,
            'file_id': file_id,
            'results': results
        }
    except Exception as e:
        print(f"Error removing tags: {e}")
        return {
            'success': False,
            'error': str(e)
        }
