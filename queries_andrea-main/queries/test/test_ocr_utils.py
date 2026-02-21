"""
Unit tests for OCR utilities.
"""
import os
import unittest
import tempfile
from unittest.mock import patch, MagicMock
import json
import base64
import sys

# Add parent directory to path to make imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from queries.module.ocr_utils import TextDetection
from queries.module import ocr_utils

class TestTextDetection(unittest.TestCase):
    """Tests for the TextDetection class."""
    
    def test_init(self):
        """Test initialization of TextDetection."""
        detection = TextDetection("Test", 90.5, (10, 20, 30, 40), 5)
        self.assertEqual(detection.text, "test")  # Should be lowercase
        self.assertEqual(detection.confidence, 90.5)
        self.assertEqual(detection.bbox, (10, 20, 30, 40))
        self.assertEqual(detection.frame_idx, 5)
    
    def test_similarity(self):
        """Test similarity calculation between TextDetections."""
        detection1 = TextDetection("pigeon", 90.0)
        detection2 = TextDetection("Pigeon", 85.0)
        detection3 = TextDetection("crow", 80.0)
        
        # Same word, different case
        self.assertAlmostEqual(detection1.similarity(detection2), 1.0)
        
        # Different words
        self.assertLess(detection1.similarity(detection3), 0.5)
    
    def test_is_similar(self):
        """Test is_similar method with different thresholds."""
        detection1 = TextDetection("pigeon", 90.0)
        detection2 = TextDetection("pigeons", 85.0)
        
        # Should be similar with default threshold
        self.assertTrue(detection1.is_similar(detection2))
        
        # Should not be similar with higher threshold
        self.assertFalse(detection1.is_similar(detection2, threshold=0.95))


class TestOCRUtils(unittest.TestCase):
    """Tests for OCR utility functions."""
    
    def setUp(self):
        """Set up test data."""
        # Create a temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up after tests."""
        # Remove temporary directory
        import shutil
        shutil.rmtree(self.temp_dir)
    
    @patch('pytesseract.image_to_data')
    def test_extract_text_from_image(self, mock_image_to_data):
        """Test extracting text from an image."""
        # Mock pytesseract response
        mock_image_to_data.return_value = {
            'text': ['', 'pigeon', '', 'crow', ''],
            'conf': [-1, 90.5, -1, 85.3, -1],
            'left': [0, 100, 0, 300, 0],
            'top': [0, 100, 0, 200, 0],
            'width': [0, 50, 0, 60, 0],
            'height': [0, 20, 0, 25, 0]
        }
        
        # Create a simple test image
        test_image_path = os.path.join(self.temp_dir, 'test_image.jpg')
        with open(test_image_path, 'wb') as f:
            # Simple 1x1 black JPEG
            f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x01\x00\x48\x00\x48\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xdb\x00C\x01\t\t\t\x0c\x0b\x0c\x18\r\r\x182!\x1c!22222222222222222222222222222222222222222222222222\xff\xc0\x00\x11\x08\x00\x01\x00\x01\x03\x01"\x00\x02\x11\x01\x03\x11\x01\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xc4\x00\x1f\x01\x00\x03\x01\x01\x01\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x11\x00\x02\x01\x02\x04\x04\x03\x04\x07\x05\x04\x04\x00\x01\x02w\x00\x01\x02\x03\x11\x04\x05!1\x06\x12AQ\x07aq\x13"2\x81\x08\x14B\x91\xa1\xb1\xc1\t#3R\xf0\x15br\xd1\n\x16$4\xe1%\xf1\x17\x18\x19\x1a&\'()*56789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x82\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x0c\x03\x01\x00\x02\x11\x03\x11\x00?\x00\xfe\xfe(\xa2\x8a\x00\xff\xd9')
        
        # Read the test image
        with open(test_image_path, 'rb') as f:
            image_data = f.read()
        
        # Test the function
        result = ocr_utils.extract_text_from_image(image_data)
        
        # Check results
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].text, "pigeon")
        self.assertEqual(result[1].text, "crow")
    
    def test_deduplicate_text_results(self):
        """Test deduplication of text detection results."""
        # Create test detections
        detections = [
            TextDetection("pigeon", 95.0, (100, 100, 50, 20)),
            TextDetection("Pigeon", 90.0, (105, 105, 50, 20)),  # Duplicate
            TextDetection("crow", 85.0, (300, 200, 60, 25)),
            TextDetection("crow", 80.0, (500, 500, 60, 25)),    # Not a duplicate (different position)
            TextDetection("eagle", 75.0, (200, 300, 70, 30))
        ]
        
        # Test deduplication
        unique = ocr_utils.deduplicate_text_results(detections)
        
        # Should have 4 unique detections (pigeon should be deduplicated)
        self.assertEqual(len(unique), 4)
        
        # Check the remaining detections
        texts = [d.text for d in unique]
        self.assertIn("pigeon", texts)
        self.assertIn("crow", texts)
        self.assertIn("eagle", texts)
        
        # Test with different thresholds
        unique_strict = ocr_utils.deduplicate_text_results(detections, similarity_threshold=0.95)
        self.assertEqual(len(unique_strict), 5)  # No deduplication with high threshold
    
    def test_format_tags_with_counts(self):
        """Test formatting text detections as tag counts."""
        # Create test detections
        detections = [
            TextDetection("pigeon", 95.0),
            TextDetection("Pigeon", 90.0),  # Same as first, should be counted together
            TextDetection("crow", 85.0),
            TextDetection("crow", 80.0),     # Same as third
            TextDetection("eagle", 75.0)
        ]
        
        # Test formatting
        tag_counts = ocr_utils.format_tags_with_counts(detections)
        
        # Check counts
        self.assertEqual(tag_counts["pigeon"], 2)
        self.assertEqual(tag_counts["crow"], 2)
        self.assertEqual(tag_counts["eagle"], 1)
    
    @patch('queries.module.ocr_utils.extract_text_from_image')
    def test_extract_tags_from_image_file(self, mock_extract):
        """Test extracting tags from an image file."""
        # Mock extract_text_from_image
        mock_extract.return_value = [
            TextDetection("pigeon", 95.0),
            TextDetection("crow", 85.0),
            TextDetection("pigeon", 80.0)
        ]
        
        # Test function
        result = ocr_utils.extract_tags_from_image_file(b'test_image')
        
        # Check result
        self.assertEqual(result["pigeon"], 2)
        self.assertEqual(result["crow"], 1)
    
    @patch('queries.module.ocr_utils.extract_text_from_video')
    def test_extract_tags_from_video_file(self, mock_extract):
        """Test extracting tags from a video file."""
        # Mock extract_text_from_video
        mock_extract.return_value = [
            TextDetection("pigeon", 95.0, frame_idx=0),
            TextDetection("crow", 85.0, frame_idx=10),
            TextDetection("crow", 80.0, frame_idx=20),
            TextDetection("eagle", 75.0, frame_idx=30)
        ]
        
        # Test function
        result = ocr_utils.extract_tags_from_video_file(b'test_video')
        
        # Check result
        self.assertEqual(result["pigeon"], 1)
        self.assertEqual(result["crow"], 2)
        self.assertEqual(result["eagle"], 1)
    
    @patch('cv2.VideoCapture')
    @patch('queries.module.ocr_utils.extract_text_from_image')
    def test_extract_text_from_video(self, mock_extract_image, mock_video_capture):
        """Test extracting text from a video."""
        # Mock VideoCapture
        mock_cap = MagicMock()
        mock_cap.get.side_effect = lambda prop: {
            1: 100,  # Frame count
            5: 10    # FPS
        }.get(prop, 0)
        
        mock_cap.read.return_value = (True, MagicMock())
        mock_video_capture.return_value = mock_cap
        
        # Mock extract_text_from_image for each frame
        mock_extract_image.side_effect = [
            [TextDetection("pigeon", 95.0)],
            [TextDetection("crow", 85.0)],
            []  # Empty for third frame
        ]
        
        # Test function
        result = ocr_utils.extract_text_from_video(b'test_video', sample_rate=30, max_frames=3)
        
        # Check result
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].text, "pigeon")
        self.assertEqual(result[1].text, "crow")


if __name__ == '__main__':
    unittest.main()
