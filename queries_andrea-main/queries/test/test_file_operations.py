"""
Unit tests for the file_operations module.
"""
import unittest
from unittest.mock import patch, MagicMock
import json
from boto3.dynamodb.conditions import Key

# Import the module to test
import module.file_operations as file_operations

class TestFileOperations(unittest.TestCase):
    """Test cases for file operation functions."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock objects
        self.mock_media_table = MagicMock()
        self.mock_s3_utils = MagicMock()
        
        # Set up patches
        self.media_table_patch = patch('module.file_operations.media_table', self.mock_media_table)
        self.s3_utils_patch = patch('module.file_operations.s3_utils', self.mock_s3_utils)
        
        # Start patches
        self.media_table_patch.start()
        self.s3_utils_patch.start()
        
        # Test data
        self.file_id = 'test_file_123'
        self.test_thumbnail_url = f"https://bucket.s3.amazonaws.com/thumbnails/{self.file_id}_thumb.jpg"
        self.test_original_url = f"https://bucket.s3.amazonaws.com/originals/{self.file_id}.jpg"

    def tearDown(self):
        """Tear down test fixtures."""
        # Stop patches
        self.media_table_patch.stop()
        self.s3_utils_patch.stop()

    def test_get_full_size_from_thumbnail_success_api_gateway(self):
        """Test getting full-size URL from thumbnail with API Gateway event."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock original URL retrieval
        self.mock_s3_utils.get_original_url_from_thumbnail.return_value = self.test_original_url
        
        # Mock DynamoDB query response
        self.mock_media_table.query.return_value = {
            'Items': [{
                'file_id': self.file_id,
                'media_type': 'image/jpeg'
            }]
        }
        
        # Create test event
        event = {
            'body': json.dumps({
                'thumbnail_url': self.test_thumbnail_url
            })
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(response_body['thumbnail_url'], self.test_thumbnail_url)
        self.assertEqual(response_body['image_url'], self.test_original_url)
        self.assertEqual(response_body['file_id'], self.file_id)
        self.assertEqual(response_body['media_type'], 'image/jpeg')
        
        # Verify the mocks were called correctly
        self.mock_s3_utils.get_file_id_from_url.assert_called_once_with(self.test_thumbnail_url)
        self.mock_s3_utils.get_original_url_from_thumbnail.assert_called_once_with(self.test_thumbnail_url)
        self.mock_media_table.query.assert_called_once_with(
            KeyConditionExpression=Key('file_id').eq(self.file_id)
        )

    def test_get_full_size_from_thumbnail_success_direct(self):
        """Test getting full-size URL from thumbnail with direct invocation."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock original URL retrieval
        self.mock_s3_utils.get_original_url_from_thumbnail.return_value = self.test_original_url
        
        # Mock DynamoDB query response
        self.mock_media_table.query.return_value = {
            'Items': [{
                'file_id': self.file_id,
                'media_type': 'image/jpeg'
            }]
        }
        
        # Create test event for direct invocation
        event = {
            'thumbnail_url': self.test_thumbnail_url
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(response_body['thumbnail_url'], self.test_thumbnail_url)
        self.assertEqual(response_body['image_url'], self.test_original_url)
        self.assertEqual(response_body['file_id'], self.file_id)
        self.assertEqual(response_body['media_type'], 'image/jpeg')

    def test_get_full_size_from_thumbnail_missing_url(self):
        """Test error handling when thumbnail URL is missing."""
        # Create test event with missing URL
        event = {
            'body': json.dumps({})
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 400)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Thumbnail URL is required')

    def test_get_full_size_from_thumbnail_invalid_url(self):
        """Test error handling with invalid thumbnail URL."""
        # Mock file ID extraction to fail
        self.mock_s3_utils.get_file_id_from_url.return_value = None
        
        # Create test event
        event = {
            'body': json.dumps({
                'thumbnail_url': 'invalid_url'
            })
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 404)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Could not extract file ID from the thumbnail URL')

    def test_get_full_size_from_thumbnail_original_not_found(self):
        """Test error handling when original file is not found."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock original URL retrieval to fail
        self.mock_s3_utils.get_original_url_from_thumbnail.return_value = None
        
        # Create test event
        event = {
            'body': json.dumps({
                'thumbnail_url': self.test_thumbnail_url
            })
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 404)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Original file not found for this thumbnail')

    def test_get_full_size_from_thumbnail_media_type_fallback(self):
        """Test media type fallback to URL-based type when not in file item."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock original URL retrieval
        self.mock_s3_utils.get_original_url_from_thumbnail.return_value = self.test_original_url
        
        # Mock DynamoDB query response without media_type
        self.mock_media_table.query.return_value = {
            'Items': [{
                'file_id': self.file_id
            }]
        }
        
        # Mock URL-based type detection
        self.mock_s3_utils.get_file_type_from_url.return_value = 'image/jpeg'
        
        # Create test event
        event = {
            'body': json.dumps({
                'thumbnail_url': self.test_thumbnail_url
            })
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(response_body['media_type'], 'image/jpeg')
        
        # Verify URL-based type detection was called
        self.mock_s3_utils.get_file_type_from_url.assert_called_once_with(self.test_original_url)

    def test_get_full_size_from_thumbnail_error(self):
        """Test error handling for general exceptions."""
        # Mock file ID extraction to raise an exception
        self.mock_s3_utils.get_file_id_from_url.side_effect = Exception("Test error")
        
        # Create test event
        event = {
            'body': json.dumps({
                'thumbnail_url': self.test_thumbnail_url
            })
        }
        
        # Call the function
        result = file_operations.get_full_size_from_thumbnail(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 500)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Test error')

if __name__ == '__main__':
    unittest.main()
