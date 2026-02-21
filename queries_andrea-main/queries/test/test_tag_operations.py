"""
Unit tests for the tag_operations module.
"""
import unittest
from unittest.mock import patch, MagicMock
import json

# Import the module to test
import module.tag_operations as tag_operations

class TestTagOperations(unittest.TestCase):
    """Test cases for tag operation functions."""

    def setUp(self):
        """Set up test fixtures."""
        # Create mock objects
        self.mock_media_table = MagicMock()
        self.mock_tags_table = MagicMock()
        self.mock_s3_utils = MagicMock()
        
        # Set up patches
        self.s3_utils_patch = patch('module.tag_operations.s3_utils', self.mock_s3_utils)
        self.media_table_patch = patch('module.tag_operations.media_table', self.mock_media_table)
        self.tags_table_patch = patch('module.tag_operations.tags_table', self.mock_tags_table)
        
        # Start patches
        self.s3_utils_patch.start()
        self.media_table_patch.start()
        self.tags_table_patch.start()
        
        # Test data
        self.file_id = 'test_file_123'
        self.test_url = f"https://bucket.s3.amazonaws.com/thumbnails/{self.file_id}_thumb.jpg"

    def tearDown(self):
        """Tear down test fixtures."""
        # Stop patches
        self.s3_utils_patch.stop()
        self.media_table_patch.stop()
        self.tags_table_patch.stop()

    def test_parse_tag_string_with_count(self):
        """Test parsing tag string with count."""
        tag_string = "crow,2"
        tag, count = tag_operations.parse_tag_string(tag_string)
        
        self.assertEqual(tag, "crow")
        self.assertEqual(count, 2)

    def test_parse_tag_string_without_count(self):
        """Test parsing tag string without count."""
        tag_string = "crow"
        tag, count = tag_operations.parse_tag_string(tag_string)
        
        self.assertEqual(tag, "crow")
        self.assertEqual(count, 1)  # Default count

    def test_parse_tag_string_invalid_count(self):
        """Test parsing tag string with invalid count."""
        tag_string = "crow,invalid"
        tag, count = tag_operations.parse_tag_string(tag_string)
        
        self.assertEqual(tag, "crow")
        self.assertEqual(count, 1)  # Default count

    def test_add_tags_new_tags(self):
        """Test adding new tags to a file."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag doesn't exist
        self.mock_tags_table.get_item.return_value = {}
        
        # Call the function
        result = tag_operations.add_tags(self.file_id, ["crow,2", "pigeon,1"])
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['results']), 2)
        
        # Verify tag creation calls
        self.assertEqual(self.mock_tags_table.put_item.call_count, 2)
        self.mock_tags_table.put_item.assert_any_call(
            Item={
                'file_id': self.file_id,
                'tag': 'crow',
                'Count': 2
            }
        )

    def test_add_tags_update_existing(self):
        """Test updating existing tags."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag exists
        self.mock_tags_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'tag': 'crow',
                'Count': 1
            }
        }
        
        # Call the function
        result = tag_operations.add_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['results']), 1)
        self.assertEqual(result['results'][0]['old_count'], 1)
        self.assertEqual(result['results'][0]['new_count'], 3)

    def test_add_tags_file_not_found(self):
        """Test adding tags to non-existent file."""
        # Mock file doesn't exist
        self.mock_media_table.get_item.return_value = {}
        
        # Call the function
        result = tag_operations.add_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertIn(self.file_id, result['error'])

    def test_remove_tags_partial(self):
        """Test partially removing tag counts."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag exists with count 3
        self.mock_tags_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'tag': 'crow',
                'Count': 3
            }
        }
        
        # Call the function
        result = tag_operations.remove_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['results']), 1)
        self.assertEqual(result['results'][0]['old_count'], 3)
        self.assertEqual(result['results'][0]['new_count'], 1)

    def test_remove_tags_complete(self):
        """Test completely removing tags."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag exists with count 2
        self.mock_tags_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'tag': 'crow',
                'Count': 2
            }
        }
        
        # Call the function
        result = tag_operations.remove_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['results']), 1)
        self.assertEqual(result['results'][0]['operation'], 'delete')
        self.assertEqual(result['results'][0]['old_count'], 2)

    def test_remove_tags_nonexistent(self):
        """Test removing non-existent tags."""
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag doesn't exist
        self.mock_tags_table.get_item.return_value = {}
        
        # Call the function
        result = tag_operations.remove_tags(self.file_id, ["crow,1"])
        
        # Assertions
        self.assertTrue(result['success'])
        self.assertEqual(result['file_id'], self.file_id)
        self.assertEqual(len(result['results']), 1)
        self.assertEqual(result['results'][0]['operation'], 'skip')

    def test_update_tags_add(self):
        """Test updating tags with add operation."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag doesn't exist
        self.mock_tags_table.get_item.return_value = {}
        
        # Create test event
        event = {
            'body': json.dumps({
                'url': [self.test_url],
                'operation': 1,
                'tags': ['crow,2', 'pigeon,1']
            })
        }
        
        # Call the function
        result = tag_operations.update_tags(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertTrue(response_body['all_success'])
        self.assertTrue(response_body['results'][self.test_url]['success'])

    def test_update_tags_remove(self):
        """Test updating tags with remove operation."""
        # Mock file ID extraction
        self.mock_s3_utils.get_file_id_from_url.return_value = self.file_id
        
        # Mock file exists
        self.mock_media_table.get_item.return_value = {
            'Item': {'file_id': self.file_id}
        }
        
        # Mock tag exists
        self.mock_tags_table.get_item.return_value = {
            'Item': {
                'file_id': self.file_id,
                'tag': 'crow',
                'Count': 2
            }
        }
        
        # Create test event
        event = {
            'body': json.dumps({
                'url': [self.test_url],
                'operation': 0,
                'tags': ['crow,1']
            })
        }
        
        # Call the function
        result = tag_operations.update_tags(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 200)
        self.assertTrue(response_body['all_success'])
        self.assertTrue(response_body['results'][self.test_url]['success'])

    def test_add_tags_exception(self):
        """Test handling of exceptions in add_tags."""
        # Mock get_item to raise an exception
        self.mock_media_table.get_item.side_effect = Exception("Database error")
        
        # Call the function
        result = tag_operations.add_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "Database error")

    def test_remove_tags_exception(self):
        """Test handling of exceptions in remove_tags."""
        # Mock get_item to raise an exception
        self.mock_media_table.get_item.side_effect = Exception("Database error")
        
        # Call the function
        result = tag_operations.remove_tags(self.file_id, ["crow,2"])
        
        # Assertions
        self.assertFalse(result['success'])
        self.assertIn('error', result)
        self.assertEqual(result['error'], "Database error")

    def test_update_tags_json_parse_error(self):
        """Test handling of JSON parsing errors in update_tags."""
        # Create event with invalid JSON
        event = {
            'body': 'invalid json'
        }
        
        # Call the function
        result = tag_operations.update_tags(event)
        
        # Assertions
        self.assertEqual(result['statusCode'], 500)
        response_body = json.loads(result['body'])
        self.assertIn('error', response_body)

    def test_update_tags_invalid_operation(self):
        """Test updating tags with invalid operation."""
        # Create test event with invalid operation
        event = {
            'body': json.dumps({
                'url': [self.test_url],
                'operation': 2,  # Invalid operation
                'tags': ['crow,1']
            })
        }
        
        # Call the function
        result = tag_operations.update_tags(event)
        
        # Parse the response body
        response_body = json.loads(result['body'])
        
        # Assertions
        self.assertEqual(result['statusCode'], 400)
        self.assertFalse(response_body['all_success'])

    def test_update_tags_missing_parameters(self):
        """Test updating tags with missing parameters."""
        # Test missing URLs
        event = {
            'body': json.dumps({
                'operation': 1,
                'tags': ['crow,1']
            })
        }
        
        result = tag_operations.update_tags(event)
        self.assertEqual(result['statusCode'], 400)
        
        # Test missing operation
        event = {
            'body': json.dumps({
                'url': [self.test_url],
                'tags': ['crow,1']
            })
        }
        
        result = tag_operations.update_tags(event)
        self.assertEqual(result['statusCode'], 400)
        
        # Test missing tags
        event = {
            'body': json.dumps({
                'url': [self.test_url],
                'operation': 1
            })
        }
        
        result = tag_operations.update_tags(event)
        self.assertEqual(result['statusCode'], 400)

if __name__ == '__main__':
    unittest.main()
