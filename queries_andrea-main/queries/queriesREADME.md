# Query Handler for Tagged Media System

This repository contains the backend API logic for querying and managing files using tags in a media storage/retrieval system.

## System Overview

The system uses the following AWS services:
- **Lambda** for serverless processing
- **API Gateway** for exposing endpoints
- **DynamoDB** for metadata and tag storage
- **S3** for media file storage
- **Rekognition** for tag extraction from submitted files

### S3 Bucket Structure

The S3 bucket is organized with the following structure:

- **originals/** - Contains original full-size media files
  - `<file_id>.jpg` - Original image files
  - `<file_id>.mp4` - Original video files
  - `<file_id>.mp3` - Original audio files

- **thumbnails/** - Contains thumbnail images (only for images/videos)
  - `<file_id>_thumb.jpg` - Thumbnail images

- **tageds/** - Contains tagged source files
  - `<file_id>.jpg` - Tagged image files
  - `<file_id>.mp4` - Tagged video files
  - `<file_id>.mp3` - Tagged audio files

## Database Structure

The system uses two DynamoDB tables:

### 1. Media Items Table (table1-MediaItems)

| Field         | Type   | Description                |
|---------------|--------|----------------------------|
| file_id       | String | Primary ID                 |
| thumbnail_url | String | Thumbnail for preview      |
| image_url     | String | Link to original file      |
| media_type    | String | Optional                   |
| upload_time   | String | Optional                   |
| upload_by     | String | Optional                   |

### 2. Tags Table (table2-Tags)

| Partition Key | Sort Key | Count |
|---------------|----------|-------|
| file_id       | tag      | #     |

## File Structure

- **lambda_function.py** - Main entry point for the Lambda function
- **query_by_tags.py** - Functions for querying by tags and counts
- **query_by_file.py** - Function for querying by submitted file
- **tag_operations.py** - Functions for adding/removing tags
- **file_operations.py** - Functions for file deletion and URL mapping
- **dynamo_utils.py** - Helper functions for DynamoDB operations
- **s3_utils.py** - Helper functions for S3 operations
- **routes.yaml** - API Gateway configuration

## API Endpoints

| Endpoint           | Method | Purpose                                           |
|--------------------|--------|---------------------------------------------------|
| /search-by-tags    | POST   | Find files matching tag counts                    |
| /search-by-species | POST   | Find files with at least one of the given species |
| /get-full-url      | POST   | Get original from thumbnail                       |
| /file-match-tags   | POST   | Find files with same tags as input file           |
| /edit-tags         | POST   | Add/remove tags                                   |
| /delete-files      | POST   | Delete files from S3 + DB                         |


## Deployment

### Prerequisites

1. AWS CLI installed and configured with appropriate credentials
2. Python 3.8 or higher
3. Node.js and npm (for serverless framework if using)
4. AWS Account with appropriate permissions

### Environment Setup

1. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure AWS credentials:
   ```bash
   aws configure
   ```

### Infrastructure Deployment

1. Create DynamoDB tables:
   ```bash
   # Create Media Items table
   aws dynamodb create-table \
     --table-name table1-MediaItems \
     --attribute-definitions AttributeName=file_id,AttributeType=S \
     --key-schema AttributeName=file_id,KeyType=HASH \
     --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5

   # Create Tags table
   aws dynamodb create-table \
     --table-name table2-Tags \
     --attribute-definitions \
       AttributeName=file_id,AttributeType=S \
       AttributeName=tag,AttributeType=S \
     --key-schema \
       AttributeName=file_id,KeyType=HASH \
       AttributeName=tag,KeyType=RANGE \
     --provisioned-throughput ReadCapacityUnits=5,WriteCapacityUnits=5
   ```

2. Create S3 bucket:
   ```bash
   aws s3api create-bucket \
     --bucket your-media-bucket-name \
     --create-bucket-configuration LocationConstraint=ap-southeast-2
   
   # Enable CORS for the bucket
   aws s3api put-bucket-cors --bucket your-media-bucket-name \
     --cors-configuration file://cors-config.json
   ```

3. Create IAM Role for Lambda:
   ```bash
   # Create role
   aws iam create-role \
     --role-name MediaQueryLambdaRole \
     --assume-role-policy-document file://trust-policy.json

   # Attach policies
   aws iam attach-role-policy \
     --role-name MediaQueryLambdaRole \
     --policy-arn arn:aws:iam::aws:policy/AWSLambdaBasicExecutionRole

   aws iam attach-role-policy \
     --role-name MediaQueryLambdaRole \
     --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess

   aws iam attach-role-policy \
     --role-name MediaQueryLambdaRole \
     --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess

   aws iam attach-role-policy \
     --role-name MediaQueryLambdaRole \
     --policy-arn arn:aws:iam::aws:policy/AmazonRekognitionFullAccess
   ```

4. Deploy Lambda Function:
   ```bash
   # Create deployment package
   zip -r deployment.zip . -x "*.git*" "test/*" "*.pyc"

   # Create Lambda function
   aws lambda create-function \
     --function-name MediaQueryHandler \
     --runtime python3.8 \
     --handler lambda_function.lambda_handler \
     --role arn:aws:iam::<account-id>:role/MediaQueryLambdaRole \
     --zip-file fileb://deployment.zip \
     --timeout 30 \
     --memory-size 256
   ```

5. Set up API Gateway:
   ```bash
   # Import API from routes.yaml
   aws apigateway import-rest-api --body file://routes.yaml

   # Deploy API
   aws apigateway create-deployment \
     --rest-api-id <api-id> \
     --stage-name prod
   ```

### Environment Variables

Configure these environment variables in the Lambda function:

```json
{
  "MEDIA_TABLE_NAME": "table1-MediaItems",
  "TAGS_TABLE_NAME": "table2-Tags",
  "S3_BUCKET_NAME": "your-media-bucket-name",
  "AWS_REGION": "ap-southeast-2"
}
```

### Required Files

1. `trust-policy.json`:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Principal": {
           "Service": "lambda.amazonaws.com"
         },
         "Action": "sts:AssumeRole"
       }
     ]
   }
   ```

2. `cors-config.json`:
   ```json
   {
     "CORSRules": [
       {
         "AllowedOrigins": ["*"],
         "AllowedHeaders": ["*"],
         "AllowedMethods": ["GET", "PUT", "POST", "DELETE"],
         "MaxAgeSeconds": 3000
       }
     ]
   }
   ```

### Verification

1. Test DynamoDB tables:
   ```bash
   aws dynamodb describe-table --table-name table1-MediaItems
   aws dynamodb describe-table --table-name table2-Tags
   ```

2. Test S3 bucket:
   ```bash
   aws s3 ls s3://your-media-bucket-name
   ```

3. Test Lambda function:
   ```bash
   aws lambda invoke \
     --function-name MediaQueryHandler \
     --payload '{"body": "{\"url\": [\"test.jpg\"]}"}' \
     response.json
   ```

### Monitoring and Logging

1. View Lambda logs:
   ```bash
   aws logs get-log-events \
     --log-group-name /aws/lambda/MediaQueryHandler \
     --log-stream-name <log-stream-name>
   ```

2. Set up CloudWatch alarms:
   ```bash
   aws cloudwatch put-metric-alarm \
     --alarm-name MediaQueryHandlerErrors \
     --alarm-description "Alert on Lambda errors" \
     --metric-name Errors \
     --namespace AWS/Lambda \
     --statistic Sum \
     --period 300 \
     --threshold 1 \
     --comparison-operator GreaterThanThreshold \
     --evaluation-periods 1 \
     --dimensions Name=FunctionName,Value=MediaQueryHandler \
     --alarm-actions <sns-topic-arn>
   ```

### Cleanup

To remove all resources:
```bash
# Delete Lambda function
aws lambda delete-function --function-name MediaQueryHandler

# Delete DynamoDB tables
aws dynamodb delete-table --table-name table1-MediaItems
aws dynamodb delete-table --table-name table2-Tags

# Empty and delete S3 bucket
aws s3 rm s3://your-media-bucket-name --recursive
aws s3api delete-bucket --bucket your-media-bucket-name

# Delete IAM role and policies
aws iam detach-role-policy --role-name MediaQueryLambdaRole --policy-arn arn:aws:iam::aws:policy/AWSLambdaBasicExecutionRole
aws iam detach-role-policy --role-name MediaQueryLambdaRole --policy-arn arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess
aws iam detach-role-policy --role-name MediaQueryLambdaRole --policy-arn arn:aws:iam::aws:policy/AmazonS3FullAccess
aws iam detach-role-policy --role-name MediaQueryLambdaRole --policy-arn arn:aws:iam::aws:policy/AmazonRekognitionFullAccess
aws iam delete-role --role-name MediaQueryLambdaRole
```

## Error Handling

All API endpoints include proper error handling with appropriate HTTP status codes:

- 200: Successful operation
- 400: Invalid input
- 404: Resource not found
- 500: Server error

Each error response includes a descriptive error message to help with debugging.


## Usage Examples

### 1. Query by Tags and Counts

```bash
curl -X POST https://api-endpoint.com/search-by-tags \
  -H "Content-Type: application/json" \
  -d '{"pigeon": 2, "crow": 1}'
```

Response:
```json
{
  "links": [
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",
    "https://bucket.s3.amazonaws.com/originals/def456.mp4"
  ],
  "count": 2
}
```

### 2. Query by Tags Only

```bash
curl -X POST https://api-endpoint.com/search-by-species \
  -H "Content-Type: application/json" \
  -d '["pigeon", "crow"]'
```

Response:
```json
{
  "links": [
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg",
    "https://bucket.s3.amazonaws.com/originals/ghi789.mp4"
  ],
  "count": 3
}
```

### 3. Get Full-Size Image from Thumbnail

```bash
curl -X POST https://api-endpoint.com/get-full-url \
  -H "Content-Type: application/json" \
  -d '{"thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg"}'
```

Response:
```json
{
  "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg",
  "image_url": "https://bucket.s3.amazonaws.com/images/image1.jpg",
  "file_id": "file123"
}
```

### 4. Add Tags

```bash
curl -X POST https://api-endpoint.com/edit-tags \
  -H "Content-Type: application/json" \
  -d '{
    "url": [
      "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg",
      "https://bucket.s3.amazonaws.com/thumbnails/image2.jpg"
    ],
    "operation": 1,
    "tags": ["crow,1", "pigeon,2"]
  }'
```

Response:
```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg": {
      "success": true,
      "file_id": "file123",
      "results": [
        {
          "tag": "crow",
          "operation": "update",
          "old_count": 1,
          "new_count": 2
        },
        {
          "tag": "pigeon",
          "operation": "create",
          "count": 2
        }
      ]
    },
    "https://bucket.s3.amazonaws.com/thumbnails/image2.jpg": {
      "success": true,
      "file_id": "file456",
      "results": [
        {
          "tag": "crow",
          "operation": "create",
          "count": 1
        },
        {
          "tag": "pigeon",
          "operation": "create",
          "count": 2
        }
      ]
    }
  },
  "all_success": true
}
```

### 5. Remove Tags

```bash
curl -X POST https://api-endpoint.com/edit-tags \
  -H "Content-Type: application/json" \
  -d '{
    "url": ["https://bucket.s3.amazonaws.com/thumbnails/image1.jpg"],
    "operation": 0,
    "tags": ["crow,1"]
  }'
```

Response:
```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg": {
      "success": true,
      "file_id": "file123",
      "results": [
        {
          "tag": "crow",
          "operation": "update",
          "old_count": 2,
          "new_count": 1
        }
      ]
    }
  },
  "all_success": true
}
```

### 6. Delete Files

```bash
curl -X POST https://api-endpoint.com/delete-files \
  -H "Content-Type: application/json" \
  -d '{
    "url": [
      "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg",
      "https://bucket.s3.amazonaws.com/thumbnails/image2.jpg"
    ]
  }'
```

Response:
```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/image1.jpg": {
      "success": true,
      "file_id": "file123",
      "s3_results": {
        "thumbnail": true,
        "image": true
      },
      "tags_deleted": [
        {
          "tag": "crow",
          "deleted": true
        },
        {
          "tag": "pigeon",
          "deleted": true
        }
      ],
      "file_entry_deleted": true
    },
    "https://bucket.s3.amazonaws.com/thumbnails/image2.jpg": {
      "success": true,
      "file_id": "file456",
      "s3_results": {
        "thumbnail": true,
        "image": true
      },
      "tags_deleted": [
        {
          "tag": "sparrow",
          "deleted": true
        }
      ],
      "file_entry_deleted": true
    }
  },
  "total": 2,
  "successful": 2,
  "failed": 0
}
```
