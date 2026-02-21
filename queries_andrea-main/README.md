# Tagged Media System

A serverless AWS-based system for uploading, storing, querying, and managing media files using tags.

## Components

### File Upload Service

The file upload service handles the processing of new media files:

- **Thumbnail Generation**: Creates thumbnails for images and videos
- **DynamoDB Integration**: Stores file metadata in DynamoDB
- **Main Files**:
  - `file_upload/lambda_function.py`: Main entry point for upload processing

### Query Service

The query service provides functionality to search and manage tagged media:

- **Query Functions**:
  - Query by tags with specific counts
  - Query by matching any tags
  - Query by analyzing similar files
  - Tag editing (add/remove)
  - File deletion
  
- **Storage Utils**:
  - **S3 Operations**: Handle file storage and retrieval
    - `queries/storeage_utils/s3_utils.py`: S3 bucket operations
  - **DynamoDB Operations**: Manage tag and file metadata
    - `queries/storeage_utils/dynamo_utils.py`: Database operations

- **Main Files**:
  - `queries/lambda_function.py`: Main Lambda handler
  - `queries/module/query_by_tags.py`: Tag-based queries
  - `queries/module/query_by_file.py`: File-based queries
  - `queries/module/edit-tags/tag_operations.py`: Tag management
  - `queries/module/get-full-url/file_operations.py`: URL 
  - `queries/module/ocr_utils.py`: OCR processing for mediamapping
  - `queries/APIgateway_routes.yaml`: API configuration

## Testing

### Local Testing

Python unit tests to verify functionality without AWS resources:

- **Test Files**:
  - `queries/test/test_query_by_file.py`: Tests for file query logic
  - `queries/test/test_query_by_tags.py`: Tests for tag query logic
  - `queries/test/test_tag_operations.py`: Tests for tag management
  - `queries/test/test_ocr_utils.py`: Tests for OCR functionality
  - `queries/test/test_file_operations.py`: Tests for file operations
  - `queries/test/conftest.py`: Test configuration and fixtures

- **How to Run**:
  - See `queries/test/testREADME.md` for test setup instructions

### AWS Integration Testing

Scripts to test Lambda functions with real AWS resources:

- **Test Scripts**:
  - `queries/aws-test-events/test-lambda.ps1`: Test query Lambda
  - `queries/aws-test-events/test_edit_tags_lambda.ps1`: Test tag editing
  - `queries/aws-test-events/test_with_actual_data.ps1`: Test with production data
  - `queries/aws-test-events/run_debug_test.py`: Python test runner

- **Deployment Scripts**:
  - `queries/aws-test-events/update_lambda.ps1`: Update query Lambda
  - `queries/aws-test-events/update_edit_tags_lambda.ps1`: Update tag editing Lambda

- **Test Event Files**:
  - `queries/aws-test-events/query_by_file.json`: File query test event
  - `queries/aws-test-events/query_by_tags.json`: Tag query test event
  - `queries/aws-test-events/delet_file.json`: File deletion test event

## Frontend Integration

The API supports multiple operations for frontend integration:

### API Endpoints

1. `/search-by-tags` (POST): Find files matching ALL specified tags with counts
2. `/search-by-species` (POST): Find files matching ANY of the specified tags
3. `/get-full-url` (POST): Get original file URL from a thumbnail URL
4. `/file-match-tags` (POST): Find files with the same tags as a submitted file
5. `/edit-tags` (POST): Add or remove tags from files
6. `/delete-files` (POST): Delete files and their associated tags

For detailed API documentation, see `queries`.
