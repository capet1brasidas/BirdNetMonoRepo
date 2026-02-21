





Here's a **clean, organized summary** of the test cases, focusing on what **frontend engineers need** to know: the **input** structure and **expected response format**. I’ve **removed the error messages** and reformatted it to be **clear and concise**.

---

### ✅ API Endpoint: `POST /query_by_tags`

**Request Body Format:**

```json
{
  "tag_name": count
}
```

You can submit **one or more tags** with a count. The system checks for matches in the database.

---

### 🔹 Test Case 1: Tag Not Found

**Input:**

```json
{
  "body": {
    "aaa": 99
  }
}
```

**Expected Response:**

```json
{
  "links": [],
  "count": 0,
  "not_found": "aaa",
  "message": "Tag 'aaa' with count 99 not found"
}
```

---

### 🔹 Test Case 2: Invalid Tag

**Input:**

```json
{
  "body": {
    "asdf": 2
  }
}
```

**Expected Response:**

```json
{
  "links": [],
  "count": 0,
  "not_found": "asdf",
  "message": "Tag 'asdf' with count 2 not found"
}
```

---

### 🔹 Test Case 3: Invalid Tag + Count

**Input:**

```json
{
  "body": {
    "aada": 99
  }
}
```

**Expected Response:**

```json
{
  "links": [],
  "count": 0,
  "not_found": "aada",
  "message": "Tag 'aada' with count 99 not found"
}
```

---

### 🔹 Test Case 4: Valid Tag + Count (Single Result)

**Input:**

```json
{
  "body": {
    "corw": 27
  }
}
```

**Expected Response:**

```json
{
  "links": [
    {
      "file_id": "crows_3",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_3_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:06.675858"
    }
  ],
  "count": 1,
  "tag": "corw",
  "count_required": 27
}
```

---

### 🔹 Test Case 5: Multiple Tags (Only One Valid, Expected Results)

**Input:**

```json
{
  "body": {
    "bbb": 4,
    "corw": 18
  }
}
```

**Expected Response:**

```json
{
  "links": [
    {
      "file_id": "crows_1",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    },
    {
      "file_id": "crows_3",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_3_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:06.675858"
    }
  ],
  "count": 2,
  "tags": {
    "bbb": 2,
    "corw": 18
  }
}
```

---

### 🔹 Test Case 6: Multiple Tags (Both Expected to Match)

**Input:**

```json
{
  "body": {
    "bbb": 2,
    "cccc": 1
  }
}
```

**Expected Response:**

```json
{
  "links": [
    {
      "file_id": "crows_1",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    },
    {
      "file_id": "crows_3",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_3_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:06.675858"
    }
  ],
  "count": 2,
  "tags": {
    "bbb": 2,
    "cccc": 1
  }
}
```

---

### 🔹 Test Case 7: Mix of Valid + Invalid

**Input:**

```json
{
  "body": {
    "aaa": 6,
    "corw": 27
  }
}
```

**Expected Response:**

```json
{
  "links": [
    {
      "file_id": "crows_1",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_1_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:08.496370"
    },
    {
      "file_id": "crows_3",
      "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg",
      "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_3_thumbnail.jpg",
      "media_type": "image/jpeg",
      "upload_time": "2025-06-06T04:27:06.675858"
    }
  ],
  "count": 2,
  "tags": {
    "aaa": 6,
    "corw": 27
  }
}
```

---

Here’s a clean, structured summary of your test results—organized by **test case**, with only the relevant **input** and **actual output** for your frontend engineer, avoiding internal exception messages.

---

### 🖼️ `file_operations.json` - Thumbnail to Full Image Retrieval

---

#### ✅ Test: Missing thumbnail URL

**Input:**

```json
{}
```

**Response:**
Passed – server handled missing URL correctly.

---

#### ✅ Test: Invalid thumbnail URL format

**Input:**

```json
{
  "thumbnail_url": "invalid-url"
}
```

**Response:**
Passed – server correctly handled malformed URL.

---

#### ❌ Test: Get full-size image for `crows_1`

**Input:**

```json
{
  "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_1_thumbnail.jpg"
}
```

**Actual Output:**

```json
{
  "file_id": "crows_1",
  "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg",
  "tags": [{"tag": "bbb", "count": "4"}]
}
```

**Expected tag:** `"crow": "7"` — the response returned `"bbb": "4"` instead.

---

#### ❌ Test: Get full-size image for `crows_2`

**Input:**

```json
{
  "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_2_thumbnail.jpg"
}
```

**Actual Output:**

```json
{
  "file_id": "crows_2",
  "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_2.jpg",
  "tags": [{"tag": "cccc", "count": "2"}]
}
```

**Expected tag:** `"crow": "6"` — returned tag doesn't match expected label and count.

---

#### ❌ Test: Get full-size image for `crows_3`

**Input:**

```json
{
  "thumbnail_url": "https://5225birdtags3-01.s3.amazonaws.com/thumbnails/crows_3_thumbnail.jpg"
}
```

**Actual Output:**

```json
{
  "file_id": "crows_3",
  "image_url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg",
  "tags": [
    {"tag": "aaa", "count": "6"},
    {"tag": "corw", "count": "27"}
  ]
}
```

**Expected:** Only tag `"corw"` with count `18`.

---

### 🏷️ `tag_operations.json` - Tag Update Results

---

#### ❌ Test: Add tags to `crows_1` (Direct)

**Input:**

```json
{
  "url": "https://5225birdtags3-01.s3.amazonaws.com/originals/crows_1.jpg",
  "operation": 1,
  "tags": ["bbb,2"]
}
```

**Actual Output:**

```json
{
  "file_id": "crows_1",
  "results": [{"tag": "bbb", "old_count": "4", "new_count": "6"}]
}
```

**Expected Tag:** `"crow"`, count increased from 7 → 9.

---

#### ❌ Test: Add tags to `crows_3` (API Gateway)

**Input:**

```json
{
  "url": ["https://5225birdtags3-01.s3.amazonaws.com/originals/crows_3.jpg"],
  "operation": 1,
  "tags": ["aaa,3"]
}
```

**Actual Output:**

```json
{
  "file_id": "crows_3",
  "results": [{"tag": "aaa", "old_count": "3", "new_count": "6"}]
}
```

**Expected Update:** Tag `"corw"` count from 18 → 21 (not `"aaa"`).

---

If you'd like, I can format this as a table or export as Markdown/CSV for your frontend engineer.


