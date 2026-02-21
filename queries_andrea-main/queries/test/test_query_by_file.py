"""
Unit tests for query_by_file module with OCR implementation.
"""
import unittest
from unittest.mock import patch, MagicMock
import json
import base64
import io
import sys
import os

# Add parent directory to path to make imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from queries.module import query_by_file
from queries.module import ocr_utils
from queries.storeage_utils import dynamo_utils


class TestQueryByFile(unittest.TestCase):
    """Tests for query_by_file module with OCR implementation."""
    
    def setUp(self):
        """Set up test data."""
        # Sample image data (1x1 black JPEG)
        self.test_image_data = b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00\x48\x00\x48\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xdb\x00C\x01\t\t\t\x0c\x0b\x0c\x18\r\r\x182!\x1c!22222222222222222222222222222222222222222222222222\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x03\x01"\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xc4\x00\x1f\x01\x00\x03\x01\x01\x01\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x11\x00\x02\x01\x02\x04\x04\x03\x04\x07\x05\x04\x04\x00\x01\x02w\x00\x01\x02\x03\x11\x04\x05!1\x06\x12AQ\x07aq\x13"2\x81\x08\x14B\x91\xa1\xb1\xc1\t#3R\xf0\x15br\xd1\n\x16$4\xe1%\xf1\x17\x18\x19\x1a&\'()*56789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x82\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00?\x00\xfe\xfe(\xa2\x8a\x00\xff\xd9'
        
        # Sample video data (just a placeholder since we'll mock everything)
        self.test_video_data = b'SAMPLE_VIDEO_DATA'
        
        # Sample tags
        self.sample_tags = {"pigeon": 2, "crow": 1, "eagle": 1}
        
        # Sample files from DynamoDB
        self.sample_files = [
            {
                "file_id": "file1",
                "thumbnail_url": "https://example.com/thumb1.jpg",
                "media_type": "image/jpeg"
            },
            {
                "file_id": "file2",
                "image_url": "https://example.com/video1.mp4",
                "media_type": "video/mp4"
            }
        ]
        
    def test_detect_file_type(self):
        """Test file type detection."""
        # Test image detection
        self.assertEqual(query_by_file.detect_file_type(self.test_image_data), 'image')
        
        # Test video detection (mock case with MP4 signature)
        mp4_data = b'\x00\x00\x00\x18ftypmp42'
        self.assertEqual(query_by_file.detect_file_type(mp4_data), 'video')
        
        # Test unknown type
        unknown_data = b'UNKNOWN_DATA_TYPE'
        self.assertEqual(query_by_file.detect_file_type(unknown_data), 'unknown')
    
    @patch('queries.module.ocr_utils.extract_tags_from_image_file')
    def test_extract_tags_from_image(self, mock_extract):
        """Test extracting tags from an image."""
        # Setup mock
        mock_extract.return_value = self.sample_tags
        
        # Test function
        result = query_by_file.extract_tags_from_image(self.test_image_data)
        
        # Verify mock was called
        mock_extract.assert_called_once_with(self.test_image_data)
        
        # Check result
        self.assertEqual(result, self.sample_tags)
        
        # Test error handling
        mock_extract.side_effect = Exception("Test error")
        result = query_by_file.extract_tags_from_image(self.test_image_data)
        
        # Should return fallback tags on error
        self.assertIn("bird", result)
        self.assertIn("pigeon", result)
        self.assertIn("crow", result)
    
    @patch('queries.module.ocr_utils.extract_tags_from_video_file')
    def test_extract_tags_from_video(self, mock_extract):
        """Test extracting tags from a video."""
        # Setup mock
        mock_extract.return_value = self.sample_tags
        
        # Test function
        result = query_by_file.extract_tags_from_video(self.test_video_data)
        
        # Verify mock was called
        mock_extract.assert_called_once_with(self.test_video_data)
        
        # Check result
        self.assertEqual(result, self.sample_tags)
        
        # Test error handling
        mock_extract.side_effect = Exception("Test error")
        result = query_by_file.extract_tags_from_video(self.test_video_data)
        
        # Should return fallback tags on error
        self.assertIn("bird", result)
        self.assertIn("pigeon", result)
        self.assertIn("crow", result)
    
    @patch('queries.module.query_by_file.detect_file_type')
    @patch('queries.module.query_by_file.extract_tags_from_image')
    @patch('queries.module.query_by_file.extract_tags_from_video')
    def test_extract_tags_from_file(self, mock_video, mock_image, mock_detect):
        """Test extracting tags from a file."""
        # Test image file
        mock_detect.return_value = 'image'
        mock_image.return_value = self.sample_tags
        
        result = query_by_file.extract_tags_from_file(self.test_image_data)
        mock_detect.assert_called_with(self.test_image_data)
        mock_image.assert_called_with(self.test_image_data)
        self.assertEqual(result, self.sample_tags)
        
        # Test video file
        mock_detect.return_value = 'video'
        mock_video.return_value = self.sample_tags
        
        result = query_by_file.extract_tags_from_file(self.test_video_data)
        mock_detect.assert_called_with(self.test_video_data)
        mock_video.assert_called_with(self.test_video_data)
        self.assertEqual(result, self.sample_tags)
        
        # Test unknown file type
        mock_detect.return_value = 'unknown'
        
        result = query_by_file.extract_tags_from_file(b'UNKNOWN_DATA')
        self.assertIn("bird", result)
        self.assertIn("pigeon", result)
        self.assertIn("crow", result)
    
    @patch('queries.module.query_by_file.extract_tags_from_file')
    @patch('queries.storeage_utils.dynamo_utils.query_by_tags_with_counts')
    def test_query_by_submitted_file(self, mock_query, mock_extract):
        """Test query_by_submitted_file function."""
        # Setup mocks
        mock_extract.return_value = self.sample_tags
        mock_query.return_value = self.sample_files
        
        # Test with base64 encoded image in body
        event = {
            'isBase64Encoded': True,
            'body': base64.b64encode(self.test_image_data).decode('utf-8')
        }
        
        response = query_by_file.query_by_submitted_file(event)
        
        # Check status code
        self.assertEqual(response['statusCode'], 200)
        
        # Parse response body
        body = json.loads(response['body'])
        
        # Check tags and links
        self.assertEqual(body['extracted_tags'], self.sample_tags)
        self.assertEqual(len(body['links']), 2)
        self.assertEqual(body['count'], 2)
        
        # Test with data URL format
        event = {
            'body': f"data:image/jpeg;base64,{base64.b64encode(self.test_image_data).decode('utf-8')}"
        }
        
        response = query_by_file.query_by_submitted_file(event)
        self.assertEqual(response['statusCode'], 200)
        
        # Test with JSON format
        event = {
            'body': json.dumps({
                'file': base64.b64encode(self.test_image_data).decode('utf-8')
            })
        }
        
        response = query_by_file.query_by_submitted_file(event)
        self.assertEqual(response['statusCode'], 200)
        
        # Test error when no tags found
        mock_extract.return_value = {}
        
        response = query_by_file.query_by_submitted_file(event)
        self.assertEqual(response['statusCode'], 400)
        self.assertIn("No tags could be extracted", json.loads(response['body'])['error'])
        
        # Test error when no file data
        event = {
            'body': '{}'
        }
        
        response = query_by_file.query_by_submitted_file(event)
        self.assertEqual(response['statusCode'], 400)
        self.assertIn("File data is required", json.loads(response['body'])['error'])
        
        # Test exception handling
        mock_extract.side_effect = Exception("Test error")
        
        event = {
            'isBase64Encoded': True,
            'body': base64.b64encode(self.test_image_data).decode('utf-8')
        }
        
        response = query_by_file.query_by_submitted_file(event)
        self.assertEqual(response['statusCode'], 500)
        self.assertIn("Test error", json.loads(response['body'])['error'])


if __name__ == '__main__':
    unittest.main()
