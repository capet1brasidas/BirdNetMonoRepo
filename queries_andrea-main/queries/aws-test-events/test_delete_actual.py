"""
Test script for testing the delete_file functionality with actual AWS resources.
This script will:
1. Set up test data in S3 and DynamoDB
2. Test the delete functionality
3. Verify the deletion worked
"""

import json
import boto3
import os
import subprocess
import sys
import time
from module.delet_file import delete_files
from botocore.exceptions import ClientError

# Initialize AWS clients
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
S3_BUCKET_NAME = '5225birdtags3-01'
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'

# Get tables
media_table = dynamodb.Table(MEDIA_TABLE_NAME)
tags_table = dynamodb.Table(TAGS_TABLE_NAME)

def setup_test_data():
    """Set up test data for the delete tests"""
    print("\n--- Setting up test data ---")
    
    # Load setup commands from the test file
    with open('queries/aws-test-events/delet_file.json', 'r') as f:
        test_data = json.load(f)
    
    setup_commands = test_data['test_runner']['setup']['commands']
    
    # Run setup commands
    for cmd_info in setup_commands:
        print(f"Running: {cmd_info['description']}")
        try:
            # Execute the AWS CLI command
            process = subprocess.run(cmd_info['command'], shell=True, capture_output=True, text=True)
            if process.returncode != 0 and "Item may already exist" not in process.stderr and "File already exists" not in process.stderr:
                print(f"WARNING: Command failed: {process.stderr}")
            else:
                print("SUCCESS")
        except Exception as e:
            print(f"ERROR: {str(e)}")
    
    print("Test data setup complete!")

def verify_file_exists(file_id):
    """Verify if a file exists in S3 and DynamoDB"""
    results = {
        's3_original': False,
        's3_thumbnail': False,
        'dynamodb_media': False,
        'dynamodb_tags': False
    }
    
    # Check S3 original
    try:
        s3_client.head_object(Bucket=S3_BUCKET_NAME, Key=f'originals/{file_id}.jpg')
        results['s3_original'] = True
    except Exception:
        pass
    
    # Check S3 thumbnail
    try:
        s3_client.head_object(Bucket=S3_BUCKET_NAME, Key=f'thumbnails/{file_id}_thumbnail.jpg')
        results['s3_thumbnail'] = True
    except Exception:
        pass
    
    # Check DynamoDB media table
    try:
        response = media_table.get_item(Key={'file_id': file_id})
        if 'Item' in response:
            results['dynamodb_media'] = True
    except Exception:
        pass
    
    # Check DynamoDB tags table
    try:
        response = tags_table.query(
            KeyConditionExpression=boto3.dynamodb.conditions.Key('file_id').eq(file_id)
        )
        if response.get('Items'):
            results['dynamodb_tags'] = True
    except Exception:
        pass
    
    return results

def test_delete_single_file():
    """Test deleting a single file"""
    file_id = 'crows_1'
    
    print(f"\n--- Testing deletion of single file: {file_id} ---")
    
    # Verify file exists before deletion
    before = verify_file_exists(file_id)
    print(f"Before deletion: {before}")
    
    # Proceed only if file exists
    if not (before['s3_original'] or before['dynamodb_media']):
        print(f"WARNING: File {file_id} does not exist, skipping test")
        return
    
    # Delete the file
    event = {
        'body': {
            'url': f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}.jpg"
        }
    }
    
    result = delete_files(event)
    print("\nDeletion result:")
    print(json.dumps(result, indent=2))
    
    # Verify file no longer exists
    time.sleep(1)  # Small delay to ensure deletion is complete
    after = verify_file_exists(file_id)
    print(f"After deletion: {after}")
    
    # Check if deletion was successful
    if not any(after.values()):
        print("SUCCESS: File was completely deleted")
    else:
        print("WARNING: Some file components still exist")

def test_delete_multiple_files():
    """Test deleting multiple files"""
    file_ids = ['crows_2', 'crows_3']
    
    print(f"\n--- Testing deletion of multiple files: {', '.join(file_ids)} ---")
    
    # Verify files exist before deletion
    before = {}
    for file_id in file_ids:
        before[file_id] = verify_file_exists(file_id)
    
    print("Before deletion:")
    for file_id, status in before.items():
        print(f"  {file_id}: {status}")
    
    # Proceed only if at least one file exists
    if not any(before[file_id]['s3_original'] or before[file_id]['dynamodb_media'] for file_id in file_ids):
        print(f"WARNING: None of the files exist, skipping test")
        return
    
    # Delete the files
    urls = [f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}.jpg" for file_id in file_ids]
    event = {
        'body': {
            'url': urls
        }
    }
    
    result = delete_files(event)
    print("\nDeletion result:")
    print(json.dumps(result, indent=2))
    
    # Verify files no longer exist
    time.sleep(1)  # Small delay to ensure deletion is complete
    after = {}
    for file_id in file_ids:
        after[file_id] = verify_file_exists(file_id)
    
    print("After deletion:")
    for file_id, status in after.items():
        print(f"  {file_id}: {status}")
    
    # Check if deletion was successful
    if not any(any(status.values()) for status in after.values()):
        print("SUCCESS: All files were completely deleted")
    else:
        print("WARNING: Some file components still exist")

def test_nonexistent_file():
    """Test deleting a non-existent file"""
    file_id = 'nonexistent'
    
    print(f"\n--- Testing deletion of non-existent file: {file_id} ---")
    
    # Verify file doesn't exist
    before = verify_file_exists(file_id)
    print(f"Before deletion attempt: {before}")
    
    # Try to delete the file
    event = {
        'body': {
            'url': f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}.jpg"
        }
    }
    
    result = delete_files(event)
    print("\nDeletion result:")
    print(json.dumps(result, indent=2))
    
    # Check if proper error was returned
    success = False
    try:
        if (result['statusCode'] == 200 and
            result['body']['results'][f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}.jpg"]['success'] == False and
            'File with ID nonexistent not found' in result['body']['results'][f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/{file_id}.jpg"]['errors']):
            success = True
    except (KeyError, TypeError, ValueError):
        pass
    
    if isinstance(result['body'], str):
        result['body'] = json.loads(result['body'])
    
    if not success:
        print("WARNING: Unexpected response format")
    else:
        print("SUCCESS: Proper error message returned for non-existent file")

def main():
    """Run the test suite"""
    print("=== S3 and DynamoDB File Deletion Test ===")
    
    # Setup test data
    setup_test_data()
    
    # Run tests
    test_delete_single_file()
    test_delete_multiple_files()
    test_nonexistent_file()
    
    print("\n=== All tests completed ===")

if __name__ == "__main__":
    main()
