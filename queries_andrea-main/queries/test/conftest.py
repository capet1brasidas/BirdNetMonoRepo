"""
Test configuration and fixtures.
"""
import os
import pytest
import boto3
from moto import mock_dynamodb, mock_s3, mock_rekognition

# Set AWS test configuration
os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'
os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
os.environ['AWS_SECURITY_TOKEN'] = 'testing'
os.environ['AWS_SESSION_TOKEN'] = 'testing'

@pytest.fixture(scope='function')
def aws_credentials():
    """Mocked AWS Credentials for moto."""
    os.environ['AWS_ACCESS_KEY_ID'] = 'testing'
    os.environ['AWS_SECRET_ACCESS_KEY'] = 'testing'
    os.environ['AWS_SECURITY_TOKEN'] = 'testing'
    os.environ['AWS_SESSION_TOKEN'] = 'testing'
    os.environ['AWS_DEFAULT_REGION'] = 'us-east-1'

@pytest.fixture(scope='function')
def dynamodb(aws_credentials):
    """Create a mock DynamoDB resource."""
    with mock_dynamodb():
        yield boto3.resource('dynamodb', region_name='us-east-1')

@pytest.fixture(scope='function')
def s3(aws_credentials):
    """Create a mock S3 resource."""
    with mock_s3():
        yield boto3.resource('s3', region_name='us-east-1')

@pytest.fixture(scope='function')
def rekognition(aws_credentials):
    """Create a mock Rekognition client."""
    with mock_rekognition():
        yield boto3.client('rekognition', region_name='us-east-1')
