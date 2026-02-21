# Postman Testing Guide for Media Query API

This guide provides examples for testing all endpoints of the Media Query API using Postman. Each section includes a simple example request, expected response, and instructions for modifying the request for different test scenarios.

## Setup in Postman

1. Create a new request in Postman
2. Set the request type to `POST`
3. Enter the base URL for your API, e.g., `https://d32mqshkvl.execute-api.ap-southeast-2.amazonaws.com/queries01`
4. Set the content type header:
   - Key: `Content-Type`
   - Value: `application/json`
5. (no set keep false)Add the API key header:
   - Key: `x-api-key`
   - Value: `your-api-key`

## 1. Query Files by Tags and Counts

**Endpoint:** `/search-by-tags`

This endpoint allows you to search for files that match ALL specified tags with their respective counts.

### Example Request

```
{
  "pigeon": 2,
  "crow": 1
}
```

### Expected Response

```json
{
  "links": [
    {
      "file_id": "example_1",
      "image_url": "https://bucket.s3.amazonaws.com/originals/example_1.jpg",
      "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    }
  ],
  "count": 1,
  "tags": {
    "pigeon": 2,
    "crow": 1
  }
}
```

### Test Variations

- **Different tag combinations:**
  - Change the tag names and count values to test different combinations
  - Example: `{ "corw": 27 }` to find images with exactly 27 crows
  
- **Tag not found:**
  - Use non-existent tags or incorrect counts
  - Example: `{ "asdf": 2 }` should return empty results

- **Multiple tags:**
  - Add multiple tags to find images that match all criteria
  - Example: `{ "aaa": 6, "corw": 27 }`

## 2. Query Files by Tags Only (No Count)

**Endpoint:** `/search-by-species`

This endpoint allows you to search for files that match ANY of the specified tags, without considering counts.

### Example Request

```
POST /search-by-species
{
  "species": ["pigeon", "crow"]
}
```

### Expected Response

```json
{
  "links": [
    {
      "file_id": "example_1",
      "image_url": "https://bucket.s3.amazonaws.com/originals/example_1.jpg",
      "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    },
    {
      "file_id": "example_2",
      "image_url": "https://bucket.s3.amazonaws.com/originals/example_2.jpg",
      "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_2_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-05T10:36:40.483495"
    }
  ],
  "count": 2,
  "tags": ["pigeon", "crow"]
}
```

### Test Variations

- **Single tag:**
  - Use a single tag to find all images with that tag
  - Example: `{ "species": ["cccc"] }`

- **Non-existent tags:**
  - Use tags that don't exist in the system
  - Example: `{ "species": ["vvv", "uuu"] }`

- **Mixed existing and non-existent tags:**
  - Combine existing and non-existent tags
  - Example: `{ "species": ["vvv", "cccc"] }`

## 3. Query Full-Size Image by Thumbnail URL

**Endpoint:** `/get-full-url`

This endpoint retrieves the full-size image URL and metadata from a thumbnail URL.

### Example Request

```
POST /get-full-url
{
  "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_1_thumbnail.jpg"
}
```

### Expected Response

```json
{
  "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_1_thumbnail.jpg",
  "image_url": "https://bucket.s3.amazonaws.com/originals/example_1.jpg",
  "file_id": "example_1",
  "media_type": "image/jpeg",
  "upload_time": "2025-06-06T04:27:08.496370",
  "tags": [
    {
      "tag": "crow",
      "count": "7"
    }
  ]
}
```

### Test Variations

- **Different thumbnail URLs:**
  - Use different thumbnail URLs to retrieve their corresponding full-size images
  - Example: `{ "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_2_thumbnail.jpg" }`

- **Invalid thumbnail URL:**
  - Use an invalid or non-existent thumbnail URL
  - Example: `{ "thumbnail_url": "invalid-url" }`

- **Missing thumbnail URL:**
  - Omit the thumbnail URL parameter
  - Example: `{}`

## 4. Query Files by Tags in Submitted File

**Endpoint:** `/file-match-tags`

This endpoint finds files with the same tags as the submitted file.

### Example Request (Using Base64 Encoded File)

```
POST /file-match-tags
{
  "file": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
}
```

### Expected Response

```json
{
  "extracted_tags": {
    "image": 1
  },
  "links": [
    {
      "file_id": "example_1",
      "image_url": "https://bucket.s3.amazonaws.com/originals/example_1.jpg",
      "thumbnail_url": "https://bucket.s3.amazonaws.com/thumbnails/example_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    }
  ],
  "count": 1
}
```

### Test Variations

- **Different file formats:**
  - Submit different image formats (JPEG, PNG, etc.)
  - Ensure the file is properly Base64 encoded

- **Direct Base64 string:**
  - Instead of a JSON object, submit the raw Base64 string with the appropriate headers
  - Set `isBase64Encoded` to `true` in the API Gateway request

- **Data URL format:**
  - Submit the file using the data URL format
  - Example: `{ "body": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==" }`

- **Missing file data:**
  - Submit an empty request body to test error handling
  - Example: `{}`

## 5. Add or Remove Tags

**Endpoint:** `/edit-tags`

This endpoint allows you to add or remove tags from a file.

### Example Request (Add Tags)

```
POST /edit-tags
{
  "url": ["https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg"],
  "operation": 1,
  "tags": ["crow,2", "pigeon,3"]
}
```

### Expected Response (Add Tags)

```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg": {
      "success": true,
      "file_id": "example_1",
      "results": [
        {
          "tag": "crow",
          "operation": "update",
          "old_count": "7",
          "new_count": "9"
        }
      ]
    }
  },
  "all_success": true
}
```

### Example Request (Remove Tags)

```
POST /edit-tags
{
  "url": ["https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg"],
  "operation": 0,
  "tags": ["crow,2"]
}
```

### Expected Response (Remove Tags)

```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg": {
      "success": true,
      "file_id": "example_1",
      "results": [
        {
          "tag": "crow",
          "operation": "update",
          "old_count": "9",
          "new_count": "7"
        }
      ]
    }
  },
  "all_success": true
}
```

### Test Variations

- **Multiple files:**
  - Provide an array of URLs to update tags for multiple files at once
  - Example: `{ "url": ["url1", "url2"], "operation": 1, "tags": ["tag1,2"] }`

- **Multiple tags:**
  - Provide multiple tags to update in a single request
  - Example: `{ "url": ["url1"], "operation": 1, "tags": ["tag1,2", "tag2,3"] }`

- **Invalid operation:**
  - Use an invalid operation value
  - Example: `{ "url": ["url1"], "operation": 2, "tags": ["tag1,2"] }`

- **Missing parameters:**
  - Omit required parameters to test error handling
  - Example: `{ "url": ["url1"], "tags": ["tag1,2"] }` (missing operation)

## 6. Delete Files

**Endpoint:** `/delete-files`

This endpoint deletes files and their associated tags.

### Example Request (Delete Single File)

```
POST /delete-files
{
  "url": "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg"
}
```

### Expected Response (Delete Single File)

```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg": {
      "success": true,
      "file_id": "example_1",
      "s3_results": {
        "original": true,
        "thumbnail": true,
        "tagged": false
      },
      "tags_deleted": [
        {
          "tag": "crow",
          "deleted": true
        }
      ],
      "file_entry_deleted": true
    }
  },
  "total": 1,
  "successful": 1,
  "failed": 0
}
```

### Example Request (Delete Multiple Files)

```
POST /delete-files
{
  "url": [
    "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg",
    "https://bucket.s3.amazonaws.com/thumbnails/example_2.jpg"
  ]
}
```

### Expected Response (Delete Multiple Files)

```json
{
  "results": {
    "https://bucket.s3.amazonaws.com/thumbnails/example_1.jpg": {
      "success": true,
      "file_id": "example_1",
      "s3_results": {
        "original": true,
        "thumbnail": true,
        "tagged": false
      },
      "tags_deleted": [
        {
          "tag": "crow",
          "deleted": true
        }
      ],
      "file_entry_deleted": true
    },
    "https://bucket.s3.amazonaws.com/thumbnails/example_2.jpg": {
      "success": true,
      "file_id": "example_2",
      "s3_results": {
        "original": true,
        "thumbnail": true,
        "tagged": false
      },
      "tags_deleted": [
        {
          "tag": "crow",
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

### Test Variations

- **Non-existent file:**
  - Try to delete a file that doesn't exist
  - Example: `{ "url": "https://bucket.s3.amazonaws.com/thumbnails/nonexistent.jpg" }`

- **Malformed URL:**
  - Provide an invalid URL format
  - Example: `{ "url": "invalid-url-no-file-id" }`

- **Missing URL parameter:**
  - Omit the URL parameter to test error handling
  - Example: `{}`

## Tips for Testing

1. Use environment variables in Postman to easily switch between different API environments (dev, staging, prod)
2. Save request examples as Postman collections for easy reuse
3. Use Postman's Tests tab to write automated tests for validating responses
4. For file upload testing, use Postman's file selection feature to automatically convert files to Base64
5. When testing error scenarios, check both the HTTP status code and the error message in the response body
