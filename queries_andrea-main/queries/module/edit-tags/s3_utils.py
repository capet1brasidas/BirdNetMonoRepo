from typing import Optional 
import re
from typing import Dict, Any
import json


def get_file_id_from_url(file_url: str) -> Optional[str]:
    """
    Extract the file ID from a URL.
    
    Args:
        file_url (str): The URL of the file
        
    Returns:
        Optional[str]: The file ID if found, None otherwise
    """
    try:
        # Validate URL format
        if not file_url or not isinstance(file_url, str):
            print(f"Invalid URL format: {file_url}")
            return None
        
        # First try to extract based on common patterns
        if 'thumbnails/' in file_url:
            # For thumbnails: extract the file ID before _thumbnail
            match = re.search(r'/thumbnails/([^/]+?)_thumbnail\.', file_url)
            if not match:
                # Try alternate format
                match = re.search(r'/thumbnails/([^/]+?)_thumb\.', file_url)
            if match:
                # Get the original file name with extension by checking in originals folder
                file_base = match.group(1)
                # Since we don't have direct access to S3 here, use common extensions
                for ext in ['.jpg', '.jpeg', '.png', '.mp4', '.wav']:
                    if f"{file_base}{ext}" in file_url:
                        return f"{file_base}{ext}"
                return f"{file_base}.jpg"  # Default to jpg if extension can't be determined
        elif 'originals/' in file_url:
            # For originals: extract the file ID with the extension
            match = re.search(r'/originals/([^/]+\.[^/\.]+)', file_url)
            if match:
                return match.group(1)
        elif 'tageds/' in file_url:
            # For tagged sources: extract the file ID with the extension
            match = re.search(r'/tageds/([^/]+\.[^/\.]+)', file_url)
            if match:
                return match.group(1)
        
        # If the above patterns didn't match, try a more general approach
        # This is a fallback to extract the filename with extension
        parts = file_url.split('/')
        if len(parts) > 0:
            filename = parts[-1]
            # Remove any thumbnail suffix but keep extension
            if '_thumbnail.' in filename:
                base = filename.split('_thumbnail.')[0]
                ext = filename.split('_thumbnail.')[1]
                filename = f"{base}.{ext}"
            elif '_thumb.' in filename:
                base = filename.split('_thumb.')[0]
                ext = filename.split('_thumb.')[1]
                filename = f"{base}.{ext}"
            if filename:
                return filename
        
        print(f"Could not extract file ID from URL: {file_url}")
        return None
    except Exception as e:
        print(f"Error extracting file ID from URL: {e}")
        return None
