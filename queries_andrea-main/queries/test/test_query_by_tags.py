"""
Unit tests for the query_by_tags module.
"""
import unittest
from unittest.mock import patch, MagicMock
import json

# Import the module to test
import module.query_by_tags as query_by_tags

class TestQueryByTags(unittest.TestCase):
    """Test cases for tag-based query functions."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock objects
        self.mock_dynamo_utils = MagicMock()
        
        # Set up patches
        self.dynamo_utils_patch = patch('module.query_by_tags.dynamo_utils', self.mock_dynamo_utils)
        
        # Start patches
        self.dynamo_utils_patch.start()
        
        # Test data
        self.test_files = [
            {
                'file_id': 'file1',
                'thumbnail_url': 'https://bucket.s3.amazonaws.com/thumbnails/file1_thumb.jpg',
                'media_type': 'image/jpeg'
            },
            {
                'file_id': 'file2',
                'image_url': 'https://bucket.s3.amazonaws.com/originals/file2.mp4',
                'media_type': 'video/mp4'
            }
        ]

    def tearDown(self):
        """Tear down test fixtures."""
        # Stop patches
        self.dynamo_utils_patch.stop()

    def test_query_by_tags_and_counts_post_body(self):
        """Test querying by tags and counts with POST body."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_with_counts.return_value = self.test_files
        
        # Create test event with POST body
        event = {
            'body': json.dumps({
                'pigeon': 2,
                'crow': 1
            })
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_and_counts(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        self.assertIn('https://bucket.s3.amazonaws.com/thumbnails/file1_thumb.jpg', response_body['links'])
        self.assertIn('https://bucket.s3.amazonaws.com/originals/file2.mp4', response_body['links'])
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_with_counts.assert_called_once_with({
            'pigeon': 2,
            'crow': 1
        })

    def test_query_by_tags_and_counts_get_params(self):
        """Test querying by tags and counts with GET query parameters."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_with_counts.return_value = self.test_files
        
        # Create test event with GET query parameters
        event = {
            'queryStringParameters': {
                'tag1': 'pigeon',
                'count1': '2',
                'tag2': 'crow',
                'count2': '1'
            }
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_and_counts(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_with_counts.assert_called_once_with({
            'pigeon': 2,
            'crow': 1
        })

    def test_query_by_tags_and_counts_direct_invocation(self):
        """Test querying by tags and counts with direct invocation."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_with_counts.return_value = self.test_files
        
        # Create test event for direct invocation
        event = {
            'pigeon': 2,
            'crow': 1
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_and_counts(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_with_counts.assert_called_once_with(event)

    def test_query_by_tags_and_counts_error(self):
        """Test error handling in query_by_tags_and_counts."""
        # Mock the DynamoDB query to raise an exception
        self.mock_dynamo_utils.query_by_tags_with_counts.side_effect = Exception("Test error")
        
        # Create test event
        event = {
            'pigeon': 2,
            'crow': 1
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_and_counts(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 500)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Test error')

    def test_query_by_tags_only_post_body(self):
        """Test querying by tags only with POST body."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_any.return_value = self.test_files
        
        # Create test event with POST body
        event = {
            'body': json.dumps(['pigeon', 'crow'])
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_only(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_any.assert_called_once_with(['pigeon', 'crow'])

    def test_query_by_tags_only_get_params(self):
        """Test querying by tags only with GET query parameters."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_any.return_value = self.test_files
        
        # Create test event with GET query parameters
        event = {
            'queryStringParameters': {
                'tag1': 'pigeon',
                'tag2': 'crow'
            }
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_only(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_any.assert_called_once_with(['pigeon', 'crow'])

    def test_query_by_tags_only_single_tag(self):
        """Test querying by a single tag."""
        # Mock the DynamoDB query response
        self.mock_dynamo_utils.query_by_tags_any.return_value = self.test_files
        
        # Create test event with a single tag
        event = {
            'body': json.dumps('pigeon')
        }
        
        # Call the function
        result = query_by_tags.query_by_tags_only(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(len(response_body['links']), 2)
        self.assertEqual(response_body['count'], 2)
        
        # Verify the mock was called correctly
        self.mock_dynamo_utils.query_by_tags_any.assert_called_once_with(['pigeon'])

    def test_query_by_tags_only_error(self):
        """Test error handling in query_by_tags_only."""
        # Mock the DynamoDB query to raise an exception
        self.mock_dynamo_utils.query_by_tags_any.side_effect = Exception("Test error")
        
        # Create test event
        event = ['pigeon', 'crow']
        
        # Call the function
        result = query_by_tags.query_by_tags_only(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 500)
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'Test error')

if __name__ == '__main__':
    unittest.main()
