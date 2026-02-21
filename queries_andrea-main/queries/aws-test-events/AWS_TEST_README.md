# AWS Testing Guide

This guide explains how to test AWS Lambda functions by comparing expected behavior with real AWS data.

## Prerequisites

- AWS CLI installed
- Python 3.x with boto3 library
- AWS credentials configured with appropriate permissions
- PowerShell (for running test scripts)

## Testing Process

### 1. Login to AWS CLI

Configure your AWS credentials if you haven't already:

```bash
aws configure
```

Enter your:
- AWS Access Key ID
- AWS Secret Access Key
- Default region (e.g., ap-southeast-2)
- Default output format (json)

Verify your credentials are working:

```bash
aws sts get-caller-identity
```

### 2. Fetch Current AWS Data

Run the data fetch script to create a snapshot of your current AWS data:

```bash
# Navigate to the aws-test-events directory
cd queries/aws-test-events

# Run the fetch script
python fetch_aws_data.py
```

This will create `current_aws_data.json` with the current state of:
- DynamoDB tables (birdtag-medias and birdtag-tags)
- S3 bucket objects (5225birdtags3-01)

### 3. Update Test Events

Using `current_aws_data.json` as a reference, update the test event files:

1. **query_by_tags.json**:
   - Update tag counts to match current DynamoDB data
   - Example: If crow tag for crows_1 is now 7, update the expected test response

2. **file_operations.json**:
   - Ensure thumbnail and image URLs match current patterns
   - Update expected response objects

3. **tag_operations.json**:
   - Update tag counts in requests and expected responses
   - Ensure operation type (add/remove) matches current logic

4. **delet_file.json**:
   - Update file URLs to match existing files
   - Check expected deletion behavior

### 4. Run Tests

Execute the test script to run all tests:

```bash
# In the aws-test-events directory
./test-lambda.ps1
```

The script will:
- Invoke Lambda functions with test events
- Compare actual and expected responses
- Report success/failure for each test case

## Test Files Reference

- **query_by_tags.json**: Tests queries based on tag names and counts
- **file_operations.json**: Tests retrieval of file information
- **tag_operations.json**: Tests adding/removing tags to files
- **delet_file.json**: Tests file deletion operations
- **query_by_file.json**: Tests file content analysis

## File Deletion Testing Tools

Several specialized tools are available for testing and debugging file deletion operations:

### 1. debug_delete.ps1

This PowerShell script helps diagnose issues with the file deletion process by:
- Setting up test data in S3 and DynamoDB
- Checking the current state of DynamoDB tables and S3 objects
- Running a test deletion operation
- Reporting detailed results, including which step failed if any

```powershell
# Run the debug script
.\debug_delete.ps1
```

The script outputs:
- DynamoDB table contents (birdtag-medias and birdtag-tags)
- S3 bucket object status
- Lambda function configuration
- Debug information about the deletion process
- Restore commands if you need to recover test data

### 2. test_with_actual_data.ps1

This script performs a more comprehensive test on your actual AWS resources:
- Creates a backup of your current AWS data
- Prepares test files in S3 and DynamoDB
- Updates the Lambda function with debugging code
- Executes a deletion test
- Provides detailed feedback on the operation

```powershell
# Run the test with actual data
.\test_with_actual_data.ps1
```

**Important**: This script modifies actual AWS resources. Always review the confirmation prompt before proceeding.

### 3. update_lambda.ps1

Use this script to update the Lambda function with your latest code changes:

```powershell
# Update the Lambda function
.\update_lambda.ps1
```

The script:
- Creates a ZIP package of your code
- Updates the Lambda function in AWS
- Provides information about the updated function

### Common Debugging Steps

If file deletion is not working properly:

1. Check if all components are being deleted:
   - S3 objects (original and thumbnail)
   - DynamoDB metadata entry
   - DynamoDB tags

2. Verify key structure for DynamoDB operations:
   - Media table: Primary key is composite (file_id, image_url)
   - Tags table: Primary key is composite (file_id as partition key, tag as sort key)

3. Review CloudWatch logs for detailed error information:
   ```bash
   aws logs filter-log-events --log-group-name /aws/lambda/queries --filter-pattern ""
   ```

## Common Issues

1. **Test failures due to outdated expectations**:
   - Current AWS data may have changed since tests were written
   - Use `current_aws_data.json` to update test expectations

2. **Permission errors**:
   - Ensure your AWS credentials have appropriate permissions
   - Check IAM roles for DynamoDB and S3 access

3. **URL format mismatches**:
   - Pay attention to thumbnail naming (_thumbnail.jpg vs _thumb.jpg)
   - Ensure bucket name is consistent (5225birdtags3-01)

## Update Process Flow

```
+----------------+     +----------------+     +----------------+
| Login to AWS   |---->| Fetch AWS Data |---->| Update Tests   |
+----------------+     +----------------+     +----------------+
                                                     |
                                                     v
                                             +----------------+
                                             | Run Tests      |
                                             +----------------+
