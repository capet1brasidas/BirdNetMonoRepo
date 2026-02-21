# Frontend Integration Guide

This guide explains how to integrate with the Tagged Media System API from a frontend application.

## API Overview

The Tagged Media System provides several endpoints for querying and managing media files using tags:

| Endpoint           | Method | Purpose                                           |
|--------------------|--------|---------------------------------------------------|
| /search-by-tags    | POST   | Find files matching ALL specified tags with counts |
| /search-by-species | POST   | Find files matching ANY of the specified tags     |
| /get-full-url      | POST   | Get original file URL from a thumbnail URL        |
| /file-match-tags   | POST   | Find files with the same tags as a submitted file |
| /edit-tags         | POST   | Add or remove tags from files                     |
| /delete-files      | POST   | Delete files and their associated tags            |

## Base URL

Replace `https://api-endpoint.com` with your actual API Gateway URL in all examples.

## Authentication

All API requests should include an API key in the header:

```javascript
const headers = {
  'Content-Type': 'application/json',
  'x-api-key': 'YOUR_API_KEY'
};
```

## Calling the API from JavaScript

### 1. Query Files by Tags and Counts

Find files that match ALL specified tags with at least the specified counts.

```javascript
// Example: Find files with at least 2 pigeons and 1 crow
async function searchByTagsAndCounts() {
  try {
    const response = await fetch('https://api-endpoint.com/search-by-tags', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify({
        "pigeon": 2,
        "crow": 1
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error searching by tags');
    }
    
    // Process the results
    console.log(`Found ${data.count} files`);
    
    // Display thumbnails or videos
    data.links.forEach(url => {
      // For images, create image elements
      if (url.includes('thumbnails')) {
        const img = document.createElement('img');
        img.src = url;
        document.getElementById('results').appendChild(img);
      } 
      // For videos, create video elements
      else if (url.includes('originals') && url.endsWith('.mp4')) {
        const video = document.createElement('video');
        video.src = url;
        video.controls = true;
        document.getElementById('results').appendChild(video);
      }
    });
    
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}
```

### 2. Query Files by Tags Only (No Count)

Find files that match ANY of the specified tags.

```javascript
// Example: Find files with either pigeon or crow tags
async function searchByTagsOnly() {
  try {
    const response = await fetch('https://api-endpoint.com/search-by-species', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify(["pigeon", "crow"])
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error searching by species');
    }
    
    // Process the results
    console.log(`Found ${data.count} files`);
    
    // Display thumbnails or videos
    data.links.forEach(url => {
      // Handle different file types as needed
      if (url.includes('thumbnails')) {
        // Display image thumbnail
      } else if (url.includes('originals')) {
        // Handle original file (could be video, audio, etc.)
      }
    });
    
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}
```

### 3. Get Full-Size Image from Thumbnail

Retrieve the original file URL from a thumbnail URL.

```javascript
async function getFullSizeImage(thumbnailUrl) {
  try {
    const response = await fetch('https://api-endpoint.com/get-full-url', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify({
        "thumbnail_url": thumbnailUrl
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error getting full-size image');
    }
    
    // Use the original image URL
    console.log('Original image URL:', data.image_url);
    
    // Example: Open the full-size image in a modal
    const modal = document.getElementById('imageModal');
    const modalImg = document.getElementById('fullSizeImage');
    modalImg.src = data.image_url;
    modal.style.display = "block";
    
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}
```
data can be this format:
{
  "files": ["url1", "url2"]
}
  or 

{
  "body": "{\"files\": [\"url1\", \"url2\"]}"  <-- JSON string!
}


### 4. Query Files by Tags in a Submitted File

Find files with the same tags as a submitted file.

```javascript
async function findSimilarFiles(fileInput) {
  try {
    // Get the file from an input element
    const file = fileInput.files[0];
    if (!file) {
      throw new Error('No file selected');
    }
    
    // Create FormData for file upload
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('https://api-endpoint.com/file-match-tags', {
      method: 'POST',
      headers: {
        'x-api-key': 'YOUR_API_KEY'
        // Note: Don't set Content-Type when using FormData
      },
      body: formData
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error finding similar files');
    }
    
    // Display the extracted tags
    console.log('Extracted tags:', data.extracted_tags);
    
    // Display similar files
    console.log(`Found ${data.count} similar files`);
    data.links.forEach(url => {
      // Display the similar files
    });
    
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}

// Usage with a file input
document.getElementById('fileInput').addEventListener('change', (event) => {
  findSimilarFiles(event.target);
});
```

### 5. Add or Remove Tags

Update tags for one or more files.

```javascript
// Example: Add tags to files
async function addTags(urls, tags) {
  try {
    const response = await fetch('https://api-endpoint.com/edit-tags', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify({
        "url": urls,
        "operation": 1, // 1 for add, 0 for remove
        "tags": tags
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error adding tags');
    }
    
    console.log('Tags added successfully:', data);
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}

// Example: Remove tags from a file
async function removeTags(url, tags) {
  try {
    const response = await fetch('https://api-endpoint.com/edit-tags', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify({
        "url": [url],
        "operation": 0, // 0 for remove
        "tags": tags
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error removing tags');
    }
    
    console.log('Tags removed successfully:', data);
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}

// Usage examples
const addTagsButton = document.getElementById('addTagsButton');
addTagsButton.addEventListener('click', () => {
  const selectedUrls = getSelectedImageUrls(); // Function to get selected image URLs
  const tagsInput = document.getElementById('tagsInput').value;
  const tags = tagsInput.split(',').map(tag => tag.trim());
  
  addTags(selectedUrls, tags)
    .then(() => {
      alert('Tags added successfully!');
      refreshImageList(); // Refresh the image list to show updated tags
    })
    .catch(error => {
      alert(`Error adding tags: ${error.message}`);
    });
});
```

### 6. Delete Files

Delete files and their associated tags.

```javascript
async function deleteFiles(urls) {
  try {
    const response = await fetch('https://api-endpoint.com/delete-files', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify({
        "url": urls
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error || 'Error deleting files');
    }
    
    console.log(`Successfully deleted ${data.successful} out of ${data.total} files`);
    return data;
  } catch (error) {
    console.error('Error:', error);
    throw error;
  }
}

// Usage with a delete button
document.getElementById('deleteButton').addEventListener('click', () => {
  if (confirm('Are you sure you want to delete the selected files? This action cannot be undone.')) {
    const selectedUrls = getSelectedImageUrls(); // Function to get selected image URLs
    
    deleteFiles(selectedUrls)
      .then(data => {
        alert(`Successfully deleted ${data.successful} files.`);
        refreshImageList(); // Refresh the image list
      })
      .catch(error => {
        alert(`Error deleting files: ${error.message}`);
      });
  }
});
```

## Error Handling

All API endpoints return appropriate HTTP status codes:

- 200: Successful operation
- 400: Invalid input
- 404: Resource not found
- 500: Server error

Always check the response status and handle errors appropriately in your frontend code.

```javascript
async function makeApiCall(endpoint, data) {
  try {
    const response = await fetch(`https://api-endpoint.com${endpoint}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'YOUR_API_KEY'
      },
      body: JSON.stringify(data)
    });
    
    const responseData = await response.json();
    
    if (!response.ok) {
      // Handle different error types
      switch (response.status) {
        case 400:
          throw new Error(`Invalid input: ${responseData.error}`);
        case 404:
          throw new Error(`Not found: ${responseData.error}`);
        case 500:
          throw new Error(`Server error: ${responseData.error}`);
        default:
          throw new Error(responseData.error || 'Unknown error');
      }
    }
    
    return responseData;
  } catch (error) {
    console.error('API call failed:', error);
    // You might want to show an error message to the user
    document.getElementById('errorMessage').textContent = error.message;
    document.getElementById('errorContainer').style.display = 'block';
    throw error;
  }
}
```

## Example: Building a Simple Image Gallery

Here's a complete example of how to build a simple image gallery that uses the API:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Tagged Media Gallery</title>
  <style>
    .gallery {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
    }
    .thumbnail {
      width: 200px;
      height: 200px;
      object-fit: cover;
      cursor: pointer;
    }
    .modal {
      display: none;
      position: fixed;
      z-index: 1;
      left: 0;
      top: 0;
      width: 100%;
      height: 100%;
      background-color: rgba(0,0,0,0.9);
    }
    .modal-content {
      margin: auto;
      display: block;
      max-width: 90%;
      max-height: 90%;
    }
    .close {
      position: absolute;
      top: 15px;
      right: 35px;
      color: #f1f1f1;
      font-size: 40px;
      font-weight: bold;
      cursor: pointer;
    }
    .search-container {
      margin-bottom: 20px;
    }
    .error-container {
      display: none;
      background-color: #ffdddd;
      color: #ff0000;
      padding: 10px;
      margin-bottom: 10px;
      border-radius: 5px;
    }
  </style>
</head>
<body>
  <h1>Tagged Media Gallery</h1>
  
  <div id="errorContainer" class="error-container">
    <p id="errorMessage"></p>
  </div>
  
  <div class="search-container">
    <h2>Search by Tags</h2>
    <input type="text" id="tagInput" placeholder="Enter tags (e.g., pigeon:2,crow:1)">
    <button id="searchButton">Search</button>
  </div>
  
  <div class="search-container">
    <h2>Search by Species</h2>
    <input type="text" id="speciesInput" placeholder="Enter species (e.g., pigeon,crow)">
    <button id="searchSpeciesButton">Search</button>
  </div>
  
  <div class="search-container">
    <h2>Search by Similar Image</h2>
    <input type="file" id="fileInput" accept="image/*">
  </div>
  
  <h2>Results</h2>
  <div id="gallery" class="gallery"></div>
  
  <div id="imageModal" class="modal">
    <span class="close">&times;</span>
    <img id="fullSizeImage" class="modal-content">
  </div>
  
  <script>
    const API_BASE_URL = 'https://api-endpoint.com';
    const API_KEY = 'YOUR_API_KEY';
    
    const headers = {
      'Content-Type': 'application/json',
      'x-api-key': API_KEY
    };
    
    // Error handling
    function showError(message) {
      document.getElementById('errorMessage').textContent = message;
      document.getElementById('errorContainer').style.display = 'block';
    }
    
    function hideError() {
      document.getElementById('errorContainer').style.display = 'none';
    }
    
    // Search by tags and counts
    async function searchByTags(tagString) {
      try {
        hideError();
        
        // Parse tag string (format: "pigeon:2,crow:1")
        const tagPairs = tagString.split(',');
        const tagObject = {};
        
        tagPairs.forEach(pair => {
          const [tag, count] = pair.split(':');
          if (tag && count) {
            tagObject[tag.trim()] = parseInt(count.trim());
          }
        });
        
        const response = await fetch(`${API_BASE_URL}/search-by-tags`, {
          method: 'POST',
          headers,
          body: JSON.stringify(tagObject)
        });
        
        const data = await response.json();
        
        if (!response.ok) {
          throw new Error(data.error || 'Error searching by tags');
        }
        
        displayResults(data.links);
      } catch (error) {
        console.error('Error:', error);
        showError(error.message);
      }
    }
    
    // Search by species (tags only)
    async function searchBySpecies(speciesString) {
      try {
        hideError();
        
        // Parse species string (format: "pigeon,crow")
        const species = speciesString.split(',').map(s => s.trim()).filter(s => s);
        
        const response = await fetch(`${API_BASE_URL}/search-by-species`, {
          method: 'POST',
          headers,
          body: JSON.stringify(species)
        });
        
        const data = await response.json();
        
        if (!response.ok) {
          throw new Error(data.error || 'Error searching by species');
        }
        
        displayResults(data.links);
      } catch (error) {
        console.error('Error:', error);
        showError(error.message);
      }
    }
    
    // Search by similar image
    async function searchBySimilarImage(file) {
      try {
        hideError();
        
        const formData = new FormData();
        formData.append('file', file);
        
        const response = await fetch(`${API_BASE_URL}/file-match-tags`, {
          method: 'POST',
          headers: {
            'x-api-key': API_KEY
          },
          body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
          throw new Error(data.error || 'Error finding similar files');
        }
        
        displayResults(data.links);
      } catch (error) {
        console.error('Error:', error);
        showError(error.message);
      }
    }
    
    // Get full-size image
    async function getFullSizeImage(thumbnailUrl) {
      try {
        hideError();
        
        const response = await fetch(`${API_BASE_URL}/get-full-url`, {
          method: 'POST',
          headers,
          body: JSON.stringify({
            "thumbnail_url": thumbnailUrl
          })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
          throw new Error(data.error || 'Error getting full-size image');
        }
        
        return data.image_url;
      } catch (error) {
        console.error('Error:', error);
        showError(error.message);
        return null;
      }
    }
    
    // Display results in the gallery
    function displayResults(urls) {
      const gallery = document.getElementById('gallery');
      gallery.innerHTML = '';
      
      if (urls.length === 0) {
        gallery.innerHTML = '<p>No results found.</p>';
        return;
      }
      
      urls.forEach(url => {
        if (url.includes('thumbnails') || url.endsWith('.jpg') || url.endsWith('.jpeg') || url.endsWith('.png')) {
          // Display image
          const img = document.createElement('img');
          img.src = url;
          img.className = 'thumbnail';
          img.addEventListener('click', () => openModal(url));
          gallery.appendChild(img);
        } else if (url.endsWith('.mp4') || url.endsWith('.webm')) {
          // Display video
          const video = document.createElement('video');
          video.src = url;
          video.className = 'thumbnail';
          video.controls = true;
          gallery.appendChild(video);
        } else if (url.endsWith('.mp3') || url.endsWith('.wav')) {
          // Display audio
          const audio = document.createElement('audio');
          audio.src = url;
          audio.controls = true;
          
          const container = document.createElement('div');
          container.className = 'thumbnail';
          container.style.display = 'flex';
          container.style.alignItems = 'center';
          container.style.justifyContent = 'center';
          container.style.backgroundColor = '#f0f0f0';
          
          const icon = document.createElement('div');
          icon.textContent = '🔊';
          icon.style.fontSize = '48px';
          
          container.appendChild(icon);
          container.appendChild(audio);
          gallery.appendChild(container);
        }
      });
    }
    
    // Modal functionality
    async function openModal(thumbnailUrl) {
      const modal = document.getElementById('imageModal');
      const modalImg = document.getElementById('fullSizeImage');
      
      // Show loading state
      modalImg.src = '';
      modal.style.display = 'block';
      
      // Get full-size image if it's a thumbnail
      if (thumbnailUrl.includes('thumbnails')) {
        const fullSizeUrl = await getFullSizeImage(thumbnailUrl);
        if (fullSizeUrl) {
          modalImg.src = fullSizeUrl;
        } else {
          modalImg.src = thumbnailUrl;
        }
      } else {
        modalImg.src = thumbnailUrl;
      }
    }
    
    // Event listeners
    document.getElementById('searchButton').addEventListener('click', () => {
      const tagInput = document.getElementById('tagInput').value;
      if (tagInput) {
        searchByTags(tagInput);
      }
    });
    
    document.getElementById('searchSpeciesButton').addEventListener('click', () => {
      const speciesInput = document.getElementById('speciesInput').value;
      if (speciesInput) {
        searchBySpecies(speciesInput);
      }
    });
    
    document.getElementById('fileInput').addEventListener('change', (event) => {
      const file = event.target.files[0];
      if (file) {
        searchBySimilarImage(file);
      }
    });
    
    document.querySelector('.close').addEventListener('click', () => {
      document.getElementById('imageModal').style.display = 'none';
    });
    
    // Close modal when clicking outside the image
    window.addEventListener('click', (event) => {
      const modal = document.getElementById('imageModal');
      if (event.target === modal) {
        modal.style.display = 'none';
      }
    });
  </script>
</body>
</html>
```

## Conclusion

This guide demonstrates how to integrate with the Tagged Media System API from a frontend application. The examples use modern JavaScript with async/await for clean, readable code. You can adapt these examples to work with your preferred frontend framework (React, Vue, Angular, etc.).

Remember to replace `https://api-endpoint.com` with your actual API Gateway URL and `YOUR_API_KEY` with your actual API key in all examples.
