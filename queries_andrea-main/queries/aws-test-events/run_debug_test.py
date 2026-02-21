"""
Script to run the debug test case for file deletion testing
"""
import json
import subprocess
import boto3
import time
import os
import sys

# Initialize AWS clients
s3_client = boto3.client('s3')
dynamodb = boto3.resource('dynamodb')
lambda_client = boto3.client('lambda')

# Set the table names
MEDIA_TABLE_NAME = 'birdtag-medias'
TAGS_TABLE_NAME = 'birdtag-tags'
S3_BUCKET_NAME = '5225birdtags3-01'
LAMBDA_FUNCTION = 'queries'

def run_command(command, description):
    """Run a shell command and display the result"""
    print(f"\n=== {description} ===")
    print(f"Command: {command}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        print(f"Return code: {result.returncode}")
        if result.stdout:
            print(f"Output: {result.stdout}")
        if result.stderr:
            print(f"Error: {result.stderr}")
        return result
    except Exception as e:
        print(f"Exception: {str(e)}")
        return None

def setup_test_data():
    """Run the setup commands from the test file"""
    print("\n=== Setting up test data ===")
    
    # Load the test file
    with open('aws-test-events/delet_file.json', 'r') as f:
        test_data = json.load(f)
    
    # Run each setup command
    for cmd in test_data['test_runner']['setup']['commands']:
        print(f"\nRunning: {cmd['description']}")
        try:
            process = subprocess.run(cmd['command'], shell=True, capture_output=True, text=True)
            if process.returncode != 0 and "Item may already exist" not in process.stderr and "File already exists" not in process.stderr:
                print(f"ERROR: Command failed with code {process.returncode}")
                print(f"Stderr: {process.stderr}")
            else:
                print("SUCCESS")
        except Exception as e:
            print(f"ERROR: {str(e)}")

def check_dynamo_tables():
    """Check if the DynamoDB tables exist and are accessible"""
    print("\n=== Checking DynamoDB Tables ===")
    
    # Check if tables exist
    dynamodb_client = boto3.client('dynamodb')
    try:
        tables = dynamodb_client.list_tables()
        print(f"Available tables: {tables['TableNames']}")
        
        # Check if our tables are in the list
        if MEDIA_TABLE_NAME in tables['TableNames']:
            print(f"[PASS] Table {MEDIA_TABLE_NAME} exists")
        else:
            print(f"[FAIL] Table {MEDIA_TABLE_NAME} not found!")
            
        if TAGS_TABLE_NAME in tables['TableNames']:
            print(f"[PASS] Table {TAGS_TABLE_NAME} exists")
        else:
            print(f"[FAIL] Table {TAGS_TABLE_NAME} not found!")
            
    except Exception as e:
        print(f"Error listing tables: {e}")
        
    # Try to scan the tables
    try:
        media_table = dynamodb.Table(MEDIA_TABLE_NAME)
        response = media_table.scan(Limit=5)
        print(f"\nMedia table scan (first 5 items):")
        for item in response.get('Items', []):
            print(f"  - {item}")
            
        tags_table = dynamodb.Table(TAGS_TABLE_NAME)
        response = tags_table.scan(Limit=5)
        print(f"\nTags table scan (first 5 items):")
        for item in response.get('Items', []):
            print(f"  - {item}")
    except Exception as e:
        print(f"Error scanning tables: {e}")

def check_s3_objects():
    """Check if the S3 objects exist"""
    print("\n=== Checking S3 Objects ===")
    
    # Check if bucket exists
    try:
        s3_client.head_bucket(Bucket=S3_BUCKET_NAME)
        print(f"[PASS] Bucket {S3_BUCKET_NAME} exists")
    except Exception as e:
        print(f"[FAIL] Error accessing bucket {S3_BUCKET_NAME}: {e}")
        return
    
    # Check for test files
    file_paths = [
        'originals/crows_1.jpg',
        'thumbnails/crows_1_thumbnail.jpg',
        'originals/crows_2.jpg',
        'thumbnails/crows_2_thumbnail.jpg',
        'originals/crows_3.jpg',
        'thumbnails/crows_3_thumbnail.jpg'
    ]
    
    for path in file_paths:
        try:
            s3_client.head_object(Bucket=S3_BUCKET_NAME, Key=path)
            print(f"[PASS] Object {path} exists")
        except Exception as e:
            print(f"[FAIL] Object {path} not found: {e}")

def run_debug_test():
    """Run the debug test and print detailed results"""
    print("\n=== Running Debug Test ===")
    
    # Prepare the test payload
    test_event = {
        'body': {
            'url': f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/originals/crows_1.jpg"
        },
        'debug': True
    }
    
    # First check if the file exists in DynamoDB directly
    try:
        media_table = dynamodb.Table(MEDIA_TABLE_NAME)
        response = media_table.get_item(Key={'file_id': 'crows_1'})
        if 'Item' in response:
            print(f"[PASS] File 'crows_1' exists in DynamoDB: {response['Item']}")
        else:
            print(f"[FAIL] File 'crows_1' NOT FOUND in DynamoDB")
    except Exception as e:
        print(f"Error checking DynamoDB: {e}")
    
    # Invoke the Lambda function
    try:
        response = lambda_client.invoke(
            FunctionName=LAMBDA_FUNCTION,
            InvocationType='RequestResponse',
            Payload=json.dumps(test_event)
        )
        
        # Parse the response
        result = json.loads(response['Payload'].read().decode())
        print("\nLambda Response:")
        print(json.dumps(result, indent=2))
        
        # Check CloudWatch logs
        print("\nTo see detailed CloudWatch logs, run:")
        print(f"aws logs filter-log-events --log-group-name /aws/lambda/{LAMBDA_FUNCTION} --filter-pattern \"\"")
        
    except Exception as e:
        print(f"Error invoking Lambda: {e}")

def print_lambda_config():
    """Print the Lambda function configuration"""
    print("\n=== Lambda Function Configuration ===")
    
    try:
        response = lambda_client.get_function(FunctionName=LAMBDA_FUNCTION)
        config = response['Configuration']
        
        print(f"Runtime: {config.get('Runtime')}")
        print(f"Handler: {config.get('Handler')}")
        print(f"Timeout: {config.get('Timeout')} seconds")
        print(f"Memory: {config.get('MemorySize')} MB")
        print(f"Role: {config.get('Role')}")
        
        # Get environment variables
        if 'Environment' in config and 'Variables' in config['Environment']:
            print("\nEnvironment Variables:")
            for key, value in config['Environment']['Variables'].items():
                print(f"  {key}: {value}")
        else:
            print("\nNo environment variables set")
            
    except Exception as e:
        print(f"Error getting Lambda configuration: {e}")

def main():
    """Main function to run the tests"""
    print("=== File Deletion Debug Tool ===")
    
    # Setup test data
    setup_test_data()
    
    # Check DynamoDB tables
    check_dynamo_tables()
    
    # Check S3 objects
    check_s3_objects()
    
    # Print Lambda configuration
    print_lambda_config()
    
    # Run the debug test
    run_debug_test()
    
    print("\n=== Debug Complete ===")

if __name__ == "__main__":
    main()
