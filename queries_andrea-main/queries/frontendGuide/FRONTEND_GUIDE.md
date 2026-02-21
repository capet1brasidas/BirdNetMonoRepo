# Simplified Frontend API Guide

## API Endpoints Overview

1. `/search-by-tags` - Find files matching ALL specified tags with counts
2. `/search-by-species` - Find files matching ANY of the specified tags
3. `/get-full-url` - Get original file URL from a thumbnail URL
4. `/file-match-tags` - Find files with the same tags as a submitted file
5. `/edit-tags` - Add or remove tags from files
6. `/delete-files` - Delete files and their associated tags

## Endpoint Details & Examples

### 1. Query Files by Tags and Counts - `/search-by-tags` (POST)

#### Request:
```javascript
{
  "pigeon": 2,  // number - minimum count of this tag
  "crow": 1     // number - minimum count of this tag
}
```

#### Response:
```javascript
{
  "links": [
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",  // string - thumbnail URL
    "https://bucket.s3.amazonaws.com/originals/def456.mp4"          // string - video URL
  ],
  "count": 2  // number - total count of matching files
}
```

#### Situations:
- **Success**: Returns matching files with count > 0
- **No matches**: Returns empty links array with count 0
- **Invalid input**: Returns 400 error

### 2. Query Files by Tags Only - `/search-by-species` (POST)

#### Request:
```javascript
[
  "pigeon",  // string - tag name
  "crow"     // string - tag name
]
```

#### Response:
```javascript
{
  "links": [
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",  // string - thumbnail URL
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg",  // string - thumbnail URL
    "https://bucket.s3.amazonaws.com/originals/ghi789.mp4"          // string - video URL
  ],
  "count": 3  // number - total count of matching files
}
```

#### Situations:
- **Success**: Returns files matching ANY tag with count > 0
- **No matches**: Returns empty links array with count 0
- **Invalid input**: Returns 400 error

### 3. Get Full-Size Image - `/get-full-url` (POST)

#### Request:
```javascript
{
  "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg"  // string - thumbnail URL
}
```

#### Response:
```javascript
{
  "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",  // string - input thumbnail URL
  "image_url": "https://bucket.s3.amazonaws.com/originals/abc123.jpg",            // string - original file URL
  "file_id": "abc123",                                                            // string - file ID
  "media_type": "image/jpeg"                                                      // string - MIME type
}
```

#### Situations:
- **Success**: Returns full image URL and metadata
- **Thumbnail not found**: Returns 404 error
- **Original not found**: Returns 404 error with message
- **Invalid URL format**: Returns 400 error

### 4. Query by File - `/file-match-tags` (POST)

#### Request:
```
FormData with 'file' field containing the binary file data
```

#### Response:
```javascript
{
  "extracted_tags": {        // object - tags found in uploaded file
    "pigeon": 2,             // number - count of tag
    "crow": 1                // number - count of tag
  },
  "links": [                 // array - matching files
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg"
  ],
  "count": 2                 // number - total matches
}
```

#### Situations:
- **Success**: Returns extracted tags and matching files
- **No matches**: Returns tags but empty links array
- **No tags found**: Returns empty tags object and empty links
- **Invalid file**: Returns 400 error
- **Processing error**: Returns 500 error

### 5. Edit Tags - `/edit-tags` (POST)

#### Request:
```javascript
{
  "url": [           // array of strings - file URLs to update
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg"
  ],
  "operation": 1,    // number - 1 for add, 0 for remove
  "tags": [          // array of strings - tags to add/remove
    "crow,1",        // string - format: "tag,count"
    "pigeon,2"
  ]
}
```

#### Response:
```javascript
{
  "results": {       // object - results for each URL
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg": {
      "success": true,                 // boolean - operation success
      "file_id": "abc123",             // string - file ID
      "results": [                     // array - results per tag
        {
          "tag": "crow",               // string - tag name
          "operation": "update",       // string - operation performed
          "old_count": 1,              // number - previous count
          "new_count": 2               // number - new count
        },
        {
          "tag": "pigeon",
          "operation": "create",       // "create" for new tag
          "count": 2
        }
      ]
    },
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg": {
      "success": true,
      "file_id": "def456",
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
  "all_success": true    // boolean - whether all operations succeeded
}
```

#### Situations:
- **Add success**: Returns updated tag counts
- **Remove success**: Returns new tag counts or "delete" operation
- **File not found**: Returns success=false for that URL
- **Missing parameters**: Returns 400 error
- **Invalid operation**: Returns 400 error

### 6. Delete Files - `/delete-files` (POST)

#### Request:
```javascript
{
  "url": [           // array of strings - file URLs to delete
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg",
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg"
  ]
}
```

#### Response:
```javascript
{
  "results": {       // object - results for each URL
    "https://bucket.s3.amazonaws.com/thumbnails/abc123_thumb.jpg": {
      "success": true,                 // boolean - operation success
      "file_id": "abc123",             // string - file ID
      "s3_results": {                  // object - S3 deletion results
        "thumbnail": true,             // boolean - thumbnail deleted
        "image": true                  // boolean - original file deleted
      },
      "tags_deleted": [                // array - deleted tags
        {
          "tag": "crow",               // string - tag name
          "deleted": true              // boolean - deletion success
        },
        {
          "tag": "pigeon",
          "deleted": true
        }
      ],
      "file_entry_deleted": true       // boolean - metadata deleted
    },
    "https://bucket.s3.amazonaws.com/thumbnails/def456_thumb.jpg": {
      "success": true,
      "file_id": "def456",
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
  "total": 2,            // number - total files requested
  "successful": 2,       // number - successful deletions
  "failed": 0            // number - failed deletions
}
```

#### Situations:
- **Success**: Returns deletion results for each file
- **Partial success**: Returns success for some files, failure for others
- **File not found**: Returns success=false for that URL
- **Missing URLs**: Returns 400 error
- **S3 error**: Returns details of failure

## Error Handling

All endpoints return appropriate HTTP status codes:
- 200: Success (even if some operations had issues)
- 400: Bad request (missing or invalid parameters)
- 404: Resource not found
- 500: Server error

Error responses have this format:
```javascript
{
  "error": "Descriptive error message"  // string - error description
}
