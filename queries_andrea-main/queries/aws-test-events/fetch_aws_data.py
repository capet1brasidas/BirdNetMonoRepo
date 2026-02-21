"""
Fetch AWS Data Script

This script connects to AWS services and extracts data from:
- DynamoDB tables (birdtag-medias and birdtag-tags)
- S3 bucket (5225birdtags3-01)

The data is saved to a JSON file for reference and test validation.
"""
import boto3
import json
import os
from decimal import Decimal
from datetime import datetime

# Constants
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'
S3_BUCKET_NAME = '5225birdtags3-01'
OUTPUT_FILE = 'current_aws_data.json'

# Custom JSON encoder to handle Decimal and datetime objects
class AWSDataEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super(AWSDataEncoder, self).default(obj)

def fetch_dynamodb_table(table_name):
    """Fetch all items from a DynamoDB table."""
    print(f"Fetching data from DynamoDB table: {table_name}")
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(table_name)
    
    items = []
    response = table.scan()
    items.extend(response.get('Items', []))
    
    # Handle pagination
    while 'LastEvaluatedKey' in response:
        response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
        items.extend(response.get('Items', []))
    
    print(f"Retrieved {len(items)} items from {table_name}")
    return items

def fetch_s3_objects(bucket_name):
    """Fetch all object keys from an S3 bucket, organized by folder."""
    print(f"Fetching objects from S3 bucket: {bucket_name}")
    s3_client = boto3.client('s3')
    
    result = {
        'originals': [],
        'thumbnails': [],
        'tageds': [],
        'other': []
    }
    
    # List all objects in the bucket
    paginator = s3_client.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket_name)
    
    for page in pages:
        for obj in page.get('Contents', []):
            key = obj['Key']
            if key.startswith('originals/'):
                result['originals'].append(key.split('originals/')[-1])
            elif key.startswith('thumbnails/'):
                result['thumbnails'].append(key.split('thumbnails/')[-1])
            elif key.startswith('tageds/'):
                result['tageds'].append(key.split('tageds/')[-1])
            else:
                result['other'].append(key)
    
    total_files = sum(len(files) for files in result.values())
    print(f"Retrieved {total_files} objects from S3 bucket")
    return result

def main():
    """Main function to fetch and save AWS data."""
    try:
        print("Starting AWS data fetch...")
        
        # Collect data from AWS services
        data = {
            'dynamodb': {
                'media_table': fetch_dynamodb_table(MEDIA_TABLE_NAME),
                'tags_table': fetch_dynamodb_table(TAGS_TABLE_NAME)
            },
            's3': fetch_s3_objects(S3_BUCKET_NAME)
        }
        
        # Save data to JSON file
        with open(OUTPUT_FILE, 'w') as f:
            json.dump(data, f, indent=2, cls=AWSDataEncoder)
        
        print(f"Data successfully saved to {OUTPUT_FILE}")
        
        # Print a summary of the data
        print("\nData Summary:")
        print(f"  Media items: {len(data['dynamodb']['media_table'])}")
        print(f"  Tag entries: {len(data['dynamodb']['tags_table'])}")
        print(f"  S3 original files: {len(data['s3']['originals'])}")
        print(f"  S3 thumbnail files: {len(data['s3']['thumbnails'])}")
        
    except Exception as e:
        print(f"Error fetching AWS data: {e}")
        raise

if __name__ == "__main__":
    main()
