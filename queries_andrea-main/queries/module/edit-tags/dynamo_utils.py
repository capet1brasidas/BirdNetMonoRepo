from typing import List, Dict
from boto3.dynamodb.conditions import Key, Attr
import boto3

# Table names
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'

# Initialize DynamoDB tables
def init_tables(dynamodb=None):
    """Initialize DynamoDB tables."""
    if not dynamodb:
        dynamodb = boto3.resource('dynamodb')
    return dynamodb.Table(MEDIA_TABLE_NAME), dynamodb.Table(TAGS_TABLE_NAME)

# Get table references
media_table, tags_table = init_tables()

def find_file_by_id(file_id: str) -> List[Dict]:
    """
    Find a file by its ID using query with the constructed image_url.
    
    Args:
        file_id (str): The ID of the file
        
    Returns:
        List[Dict]: List of matching items
    """
    try:
        # Construct the image_url based on the file_id
        image_url = f"https://5225birdtags3-01.s3.amazonaws.com/originals/{file_id}"
        
        # Use query with file_id as partition key and image_url as sort key
        response = media_table.query(
            KeyConditionExpression=Key('file_id').eq(file_id) & Key('image_url').eq(image_url)
        )
        return response.get('Items', [])
    except Exception as e:
        print(f"Error finding file by ID: {e}")
        return []

def find_tag_by_file_id(tag_name: str, file_id: str) -> List[Dict]:
    """
    Find a tag by tag name and file ID using query.
    
    Args:
        tag_name (str): The tag name
        file_id (str): The file ID
        
    Returns:
        List[Dict]: List of matching items
    """
    try:
        # Use query with tag as partition key and file_id as sort key
        response = tags_table.query(
            KeyConditionExpression=Key('tag').eq(tag_name) & Key('file_id').eq(file_id)
        )
        return response.get('Items', [])
    except Exception as e:
        print(f"Error finding tag by file ID: {e}")
        return []
