"""
DynamoDB utility functions for the query handler.
"""
import boto3
import os
from typing import List, Dict, Any, Optional
from boto3.dynamodb.conditions import Key, Attr

# Initialize DynamoDB resources
dynamodb = boto3.resource('dynamodb')
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'
# MEDIA_TABLE_NAME = os.environ.get('MEDIA_TABLE_NAME', 'birdtag-medias')
# TAGS_TABLE_NAME = os.environ.get('TAGS_TABLE_NAME', 'birdtag-tags')
media_table = dynamodb.Table(MEDIA_TABLE_NAME)
tags_table = dynamodb.Table(TAGS_TABLE_NAME)

def get_file_by_id(file_id: str) -> Optional[Dict[str, Any]]:
    """
    Get a file from DynamoDB by its ID.
    
    Args:
        file_id (str): The ID of the file to retrieve
    
    Returns:
        Optional[Dict[str, Any]]: The file if found, None otherwise
    """
    try:
        # Query instead of get_item since file_id might be a sort key
        response = media_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id)
        )
        items = response.get('Items', [])
        return items[0] if items else None
    except Exception as e:
        print(f"Error getting file from DynamoDB: {e}")
        return None

def get_tags_for_file(file_id: str) -> List[Dict[str, Any]]:
    """
    Get all tags for a file.
    
    Args:
        file_id (str): The ID of the file
    
    Returns:
        List[Dict[str, Any]]: List of tags for the file
    """
    try:
        # Query using tag as the partition key and file_id as the sort key
        response = tags_table.query(
            IndexName='file_id-index',
            KeyConditionExpression=Key('file_id').eq(file_id)
        )
        return response.get('Items', [])
    except Exception as e:
        print(f"Error getting tags for file: {e}")
        return []

def get_files_with_tag(tag: str) -> List[str]:
    """
    Get all file IDs that have a specific tag.
    
    Args:
        tag (str): The tag to search for
    
    Returns:
        List[str]: List of file IDs with the tag
    """
    try:
        # Scan the tags table for the specific tag
        response = tags_table.scan(
            FilterExpression=Attr('tag').eq(tag)
        )
        items = response.get('Items', [])
        
        # Continue scanning if we have more items (pagination)
        while 'LastEvaluatedKey' in response:
            response = tags_table.scan(
                FilterExpression=Attr('tag').eq(tag),
                ExclusiveStartKey=response['LastEvaluatedKey']
            )
            items.extend(response.get('Items', []))
        
        # Extract file IDs
        file_ids = [item.get('file_id') for item in items if 'file_id' in item]
        return file_ids
    except Exception as e:
        print(f"Error getting files with tag: {e}")
        return []

def query_by_tags_with_counts(tag_counts: Dict[str, int]) -> List[Dict[str, Any]]:
    """
    Query files that match ALL specified tags with their respective counts.
    
    Args:
        tag_counts (Dict[str, int]): Dictionary mapping tags to their required counts
                                     e.g., {"pigeon": 2, "crow": 1}
    
    Returns:
        List[Dict[str, Any]]: List of files matching ALL tag conditions
    """
    try:
        # Get all file IDs for each tag
        file_ids_by_tag = {}
        for tag, required_count in tag_counts.items():
            # Query the tags table for the specific tag
            response = tags_table.scan(
                FilterExpression=Attr('tag').eq(tag)
            )
            items = response.get('Items', [])
            
            # Continue scanning if we have more items (pagination)
            while 'LastEvaluatedKey' in response:
                response = tags_table.scan(
                    FilterExpression=Attr('tag').eq(tag),
                    ExclusiveStartKey=response['LastEvaluatedKey']
                )
                items.extend(response.get('Items', []))
            
            # Filter items by count after retrieving them
            matching_items = []
            for item in items:
                try:
                    count = int(item.get('count', 0))
                    if count >= int(required_count):
                        matching_items.append(item)
                except (ValueError, TypeError):
                    continue
            
            # Extract file IDs from matching items
            file_ids = [item['file_id'] for item in matching_items if 'file_id' in item]
            file_ids_by_tag[tag] = file_ids
        
        # Find file IDs that match ALL tag conditions (intersection)
        if not file_ids_by_tag:
            return []
        
        # Start with the first tag's file IDs
        common_file_ids = set(file_ids_by_tag[next(iter(file_ids_by_tag))])
        
        # Intersect with each other tag's file IDs
        for file_ids in file_ids_by_tag.values():
            common_file_ids.intersection_update(file_ids)
        
        # Get the file details for each matching file ID
        matching_files = []
        for file_id in common_file_ids:
            file_item = get_file_by_id(file_id)
            if file_item:
                matching_files.append(file_item)
        
        return matching_files
    except Exception as e:
        print(f"Error in query_by_tags_with_counts: {e}")
        return []

def query_by_tags_any(tags: List[str]) -> List[Dict[str, Any]]:
    """
    Query files that match ANY of the specified tags (no count requirements).
    
    Args:
        tags (List[str]): List of tags to match
                         e.g., ["pigeon", "crow"]
    
    Returns:
        List[Dict[str, Any]]: List of files matching ANY tag condition
    """
    try:
        # Get all file IDs for each tag
        all_file_ids = set()
        for tag in tags:
            file_ids = get_files_with_tag(tag)
            all_file_ids.update(file_ids)
        
        # Get the file details for each matching file ID
        matching_files = []
        for file_id in all_file_ids:
            file_item = get_file_by_id(file_id)
            if file_item:
                matching_files.append(file_item)
        
        return matching_files
    except Exception as e:
        print(f"Error in query_by_tags_any: {e}")
        return []
