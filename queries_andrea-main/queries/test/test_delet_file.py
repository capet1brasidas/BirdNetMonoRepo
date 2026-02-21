"""
Unit tests for the file deletion functions.
"""
import unittest
from unittest.mock import patch, MagicMock
import json
import boto3
from botocore.exceptions import ClientError

# Import the module to test
import module.delet_file as delet_file

class TestDeleteFileFunctions(unittest.TestCase):
    """Test cases for file deletion functions."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock objects
        self.mock_media_table = MagicMock()
        self.mock_tags_table = MagicMock()
        self.mock_s3_utils = MagicMock()
        
        # Set up patches
        self.media_table_patch = patch('module.delet_file.media_table', self.mock_media_table)
        self.tags_table_patch = patch('module.delet_file.tags_table', self.mock_tags_table)
        self.s3_utils_patch = patch('module.delet_file.s3_utils', self.mock_s3_utils)
        
        # Start patches
        self.media_table_patch.start()
        self.tags_table_patch.start()
        self.s3_utils_patch.start()
        
        # Test data
        self.file_id = 'test_file_123'
        self.test_url = f"https://bucket.s3.amazonaws.com/thumbnails/{self.file_id}_thumb.jpg"
        
        # Mock S3 bucket name
        self.mock_s3_utils.S3_BUCKET_NAME = 'test-bucket'

    def tearDown(self):
        """Tear down test fixtures."""
        # Stop patches
        self.media_table_patch.stop()
        self.tags_table_patch.stop()
        self.s3_utils_patch.stop()

    def test_delete_file_metadata_success(self):
        """Test successful deletion of file metadata."""
        # Mock the get_item response
        self.mock_media_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'thumbnail_url': self.test_url,
                'image_url': f"https://bucket.s3.amazonaws.com/originals/{self.file_id}.jpg"
            }
        }
        
        # Mock the delete_item response
        self.mock_media_table.delete_item.return_value = {}
        
        # Call the function
        result = delet_file.delete_file_metadata(self.file_id)
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertTrue(result['file_entry_deleted'])
        
        # Verify the mock was called correctly
        self.mock_media_table.get_item.assert_called_once_with(
            Key={'file_id': self.file_id}
        )
        self.mock_media_table.delete_item.assert_called_once_with(
            Key={'file_id': self.file_id}
        )

    def test_delete_file_metadata_not_found(self):
        """Test deletion of file metadata when file is not found."""
        # Mock the get_item response for a non-existent file
        self.mock_media_table.get_item.return_value = {}
        
        # Call the function
        result = delet_file.delete_file_metadata(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertIn(self.file_id, result['error'])
        
        # Verify the mock was called correctly
        self.mock_media_table.get_item.assert_called_once_with(
            Key={'file_id': self.file_id}
        )
        # Delete_item should not be called
        self.mock_media_table.delete_item.assert_not_called()

    def test_delete_file_metadata_exception(self):
        """Test handling of exceptions during metadata deletion."""
        # Mock the get_item to raise an exception
        self.mock_media_table.get_item.side_effect = ClientError(
            {'Error': {'Code': 'InternalServerError', 'Message': 'Test error'}},
            'GetItem'
        )
        
        # Call the function
        result = delet_file.delete_file_metadata(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Verify the mock was called correctly
        self.mock_media_table.get_item.assert_called_once_with(
            Key={'file_id': self.file_id}
        )

    def test_delete_file_tags_success(self):
        """Test successful deletion of file tags."""
        # Mock tag items
        tag_items = [
            {'file_id': self.file_id, 'tag': 'tag1'},
            {'file_id': self.file_id, 'tag': 'tag2'}
        ]
        
        # Mock the query response
        self.mock_tags_table.query.return_value = {'Items': tag_items}
        
        # Mock the batch_writer
        mock_batch = MagicMock()
        self.mock_tags_table.batch_writer.return_value.__enter__.return_value = mock_batch
        
        # Call the function
        result = delet_file.delete_file_tags(self.file_id)
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['tags_deleted']), 2)
        self.assertEqual(result['tags_deleted'][0]['tag'], 'tag1')
        self.assertEqual(result['tags_deleted'][1]['tag'], 'tag2')
        
        # Verify the mocks were called correctly
        self.mock_tags_table.query.assert_called_once_with(
            KeyConditionExpression=delet_file.Key('file_id').eq(self.file_id)
        )
        
        # Verify batch delete calls
        self.assertEqual(mock_batch.delete_item.call_count, 2)
        mock_batch.delete_item.assert_any_call(
            Key={'file_id': self.file_id, 'tag': 'tag1'}
        )
        mock_batch.delete_item.assert_any_call(
            Key={'file_id': self.file_id, 'tag': 'tag2'}
        )

    def test_delete_file_tags_no_tags(self):
        """Test deletion of file tags when no tags exist."""
        # Mock empty query response
        self.mock_tags_table.query.return_value = {'Items': []}
        
        # Call the function
        result = delet_file.delete_file_tags(self.file_id)
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['tags_deleted']), 0)
        
        # Verify the mock was called correctly
        self.mock_tags_table.query.assert_called_once_with(
            KeyConditionExpression=delet_file.Key('file_id').eq(self.file_id)
        )
        
        # Batch writer should not be used
        self.mock_tags_table.batch_writer.assert_not_called()

    def test_delete_file_s3_success(self):
        """Test successful deletion of file from S3."""
        # Mock S3 deletion result
        self.mock_s3_utils.delete_file_from_s3.return_value = {
            'original': True,
            'thumbnail': True,
            'tagged': True
        }
        
        # Call the function
        result = delet_file.delete_file_s3(self.file_id)
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(result['s3_results']['original'], True)
        self.assertEqual(result['s3_results']['thumbnail'], True)
        self.assertEqual(result['s3_results']['tagged'], True)
        
        # Verify the mock was called correctly
        expected_url = f"https://{self.mock_s3_utils.S3_BUCKET_NAME}.s3.amazonaws.com/originals/{self.file_id}.jpg"
        self.mock_s3_utils.delete_file_from_s3.assert_called_once_with(expected_url)

    def test_delete_file_s3_exception(self):
        """Test handling of exceptions during S3 deletion."""
        # Mock S3 deletion to raise an exception
        self.mock_s3_utils.delete_file_from_s3.side_effect = Exception("S3 deletion error")
        
        # Call the function
        result = delet_file.delete_file_s3(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "S3 deletion error")
        
        # Verify the mock was called correctly
        expected_url = f"https://{self.mock_s3_utils.S3_BUCKET_NAME}.s3.amazonaws.com/originals/{self.file_id}.jpg"
        self.mock_s3_utils.delete_file_from_s3.assert_called_once_with(expected_url)

    def test_delete_file_success(self):
        """Test successful deletion of a file."""
        # Mock the get_item response
        self.mock_media_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'thumbnail_url': self.test_url,
                'image_url': f"https://bucket.s3.amazonaws.com/originals/{self.file_id}.jpg"
            }
        }
        
        # Mock S3 deletion result
        self.mock_s3_utils.delete_file_from_s3.return_value = {
            'original': True,
            'thumbnail': True,
            'tagged': True
        }
        
        # Mock tag items
        tag_items = [
            {'file_id': self.file_id, 'tag': 'tag1'},
            {'file_id': self.file_id, 'tag': 'tag2'}
        ]
        
        # Mock the query response
        self.mock_tags_table.query.return_value = {'Items': tag_items}
        
        # Mock the batch_writer
        mock_batch = MagicMock()
        self.mock_tags_table.batch_writer.return_value.__enter__.return_value = mock_batch
        
        # Call the function
        result = delet_file.delete_file(self.file_id)
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(result['s3_results']['original'], True)
        self.assertEqual(result['s3_results']['thumbnail'], True)
        self.assertEqual(result['s3_results']['tagged'], True)
        self.assertEqual(len(result['tags_deleted']), 2)
        self.assertTrue(result['file_entry_deleted'])

    def test_delete_file_tags_exception(self):
        """Test handling of exceptions during tag deletion."""
        # Mock query to raise an exception
        self.mock_tags_table.query.side_effect = ClientError(
            {'Error': {'Code': 'InternalServerError', 'Message': 'Test error'}},
            'Query'
        )
        
        # Call the function
        result = delet_file.delete_file_tags(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        
        # Verify the mock was called correctly
        self.mock_tags_table.query.assert_called_once_with(
            KeyConditionExpression=delet_file.Key('file_id').eq(self.file_id)
        )

    def test_delete_file_s3_failure(self):
        """Test handling of S3 deletion failure."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock S3 deletion failure
        self.mock_s3_utils.delete_file_from_s3.side_effect = Exception("S3 deletion failed")
        
        # Call the function
        result = delet_file.delete_file(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "S3 deletion failed")

    def test_delete_file_tags_failure(self):
        """Test handling of tag deletion failure."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock S3 deletion success
        self.mock_s3_utils.delete_file_from_s3.return_value = {
            'original': True,
            'thumbnail': True
        }
        
        # Mock tag deletion failure
        self.mock_tags_table.query.side_effect = Exception("Tag deletion failed")
        
        # Call the function
        result = delet_file.delete_file(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "Tag deletion failed")

    def test_delete_file_metadata_failure(self):
        """Test handling of metadata deletion failure."""
        # Mock file exists for initial check
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock S3 deletion success
        self.mock_s3_utils.delete_file_from_s3.return_value = {
            'original': True,
            'thumbnail': True
        }
        
        # Mock tag deletion success
        self.mock_tags_table.query.return_value = {'Items': []}
        
        # Mock metadata deletion failure
        self.mock_media_table.delete_item.side_effect = Exception("Metadata deletion failed")
        
        # Call the function
        result = delet_file.delete_file(self.file_id)
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "Metadata deletion failed")

    def test_delete_files_missing_urls(self):
        """Test handling of missing URLs."""
        # Create event with no URLs
        event = {
            'body': json.dumps({})
        }
        
        # Call the function
        result = delet_file.delete_files(event)
        
        # Assertions
        self.assertEqual(result['statusCode'], 400)
        response_body = json.loads(result['body'])
        self.assertIn('error', response_body)
        self.assertEqual(response_body['error'], 'URLs are required')

    def test_delete_files_invalid_urls(self):
        """Test handling of invalid URLs."""
        # Mock get_file_id_from_url to return None (invalid URL)
        self.mock_s3_utils.get_file_id_from_url.return_value = None
        
        # Create event with invalid URL
        event = {
            'body': json.dumps({
                'url': ['invalid_url']
            })
        }
        
        # Call the function
        result = delet_file.delete_files(event)
        
        # Parse the JSON response
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertEqual(response_body['total'], 1)
        self.assertEqual(response_body['successful'], 0)
        self.assertEqual(response_body['failed'], 1)
        self.assertFalse(response_body['results']['invalid_url']['success'])
        self.assertIn('No file found with URL', response_body['results']['invalid_url']['error'])

    def test_delete_files_general_exception(self):
        """Test handling of general exceptions."""
        # Create event that will cause an exception
        event = {
            'body': None  # This will cause a TypeError when trying to process
        }
        
        # Call the function
        result = delet_file.delete_files(event)
        
        # Assertions
        self.assertEqual(result['statusCode'], 500)
        response_body = json.loads(result['body'])
        self.assertIn('error', response_body)
        self.assertTrue(isinstance(response_body['error'], str))  # Error message should be a string

    def test_delete_files_success(self):
        """Test successful deletion of multiple files."""
        # Mock file IDs
        file_id1 = 'test_file_123'
        file_id2 = 'test_file_456'
        
        # Mock URLs
        url1 = f"https://bucket.s3.amazonaws.com/thumbnails/{file_id1}_thumb.jpg"
        url2 = f"https://bucket.s3.amazonaws.com/thumbnails/{file_id2}_thumb.jpg"
        
        # Mock get_file_id_from_url
        self.mock_s3_utils.get_file_id_from_url.side_effect = [file_id1, file_id2]
        
        # Mock delete_file results
        mock_delete_result1 = {
            'success': True,
            'file_id': file_id1,
            's3_results': {'original': True, 'thumbnail': True},
            'tags_deleted': [{'tag': 'tag1', 'deleted': True}],
            'file_entry_deleted': True
        }
        
        mock_delete_result2 = {
            'success': True,
            'file_id': file_id2,
            's3_results': {'original': True, 'thumbnail': True},
            'tags_deleted': [{'tag': 'tag2', 'deleted': True}],
            'file_entry_deleted': True
        }
        
        # Create a mock for delete_file
        with patch('module.delet_file.delete_file') as mock_delete_file:
            mock_delete_file.side_effect = [mock_delete_result1, mock_delete_result2]
            
            # Create event with URLs
            event = {
                'body': json.dumps({
                    'url': [url1, url2]
                })
            }
            
            # Call the function
            result = delet_file.delete_files(event)
            
            # Parse the JSON response
            response_body = json.loads(result['body'])
            
            # Assertions
            self.assertEqual(result['statusCode'], 200)
            self.assertEqual(response_body['total'], 2)
            self.assertEqual(response_body['successful'], 2)
            self.assertEqual(response_body['failed'], 0)
            self.assertTrue(response_body['results'][url1]['success'])
            self.assertTrue(response_body['results'][url2]['success'])
            
            # Verify the mocks were called correctly
            self.mock_s3_utils.get_file_id_from_url.assert_any_call(url1)
            self.mock_s3_utils.get_file_id_from_url.assert_any_call(url2)
            mock_delete_file.assert_any_call(file_id1)
            mock_delete_file.assert_any_call(file_id2)

if __name__ == '__main__':
    unittest.main()
