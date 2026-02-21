# TensorFlow Lite and OCR Implementation for Tag Recognition

This document explains the two approaches implemented for tag recognition in the AWS Lambda function: TensorFlow Lite for object recognition and Tesseract OCR for text extraction.

## Table of Contents

1. [Overview](#overview)
2. [TensorFlow Lite Implementation](#tensorflow-lite-implementation)
3. [OCR Implementation](#ocr-implementation)
4. [Deployment Guide](#deployment-guide)
5. [Testing and Troubleshooting](#testing-and-troubleshooting)
6. [Comparison and Use Cases](#comparison-and-use-cases)

## Overview

The system provides two different approaches for extracting tags from images and videos:

1. **TensorFlow Lite**: Uses machine learning to recognize objects in images and videos
2. **Tesseract OCR**: Extracts visible text from images and videos

Both implementations integrate with the existing DynamoDB infrastructure to query files based on the extracted tags.

## TensorFlow Lite Implementation

### Architecture

The TensorFlow Lite implementation uses a pre-trained MobileNet v2 model to identify objects in images and videos:

1. The system detects if the file is an image or video based on its signature
2. For images, the MobileNet model is applied directly
3. For videos, frames are sampled at regular intervals and processed
4. Recognized objects are counted and returned as tags
5. These tags are used to query the DynamoDB database

### Dependencies

```
tflite-runtime==2.9.1  # TensorFlow Lite runtime
pillow==9.5.0          # For image processing
numpy==1.21.6          # Required for TensorFlow
opencv-python-headless==4.6.0.66  # For video processing
```

## Deployment Steps

### 1. Create a Lambda Layer for TensorFlow Lite

TensorFlow Lite and OpenCV are large dependencies that should be packaged as a Lambda Layer:

use docker build
# 建立映像
docker build -t lambda-layer-tf .

# 建立並啟動容器
docker create --name extract-layer lambda-layer-tf

# 複製出 layer（重要！）
docker cp extract-layer:/layer ./python_layer

# 移除容器
docker rm extract-layer

download the package:
```bash
# TFLite
docker run -it --rm -v ${PWD}/layers/tflite:/var/task public.ecr.aws/sam/build-python3.9 `
    pip install tflite-runtime==2.9.1 -t python

# NumPy
docker run -it --rm -v ${PWD}/layers/numpy:/var/task public.ecr.aws/sam/build-python3.9 `
  pip install numpy==1.21.6 -t python

# Pillow
docker run -it --rm -v ${PWD}/layers/pillow:/var/task public.ecr.aws/sam/build-python3.9 `
    pip install pillow==9.5.0 -t python

# OpenCV
docker run -it --rm -v ${PWD}/layers/opencv:/var/task public.ecr.aws/sam/build-python3.9 `
    pip install opencv-python-headless==4.6.0.66 -t python

#pytesseract
docker run -it --rm -v ${PWD}/layers/pytesseract:/var/task public.ecr.aws/sam/build-python3.9 `
    pip install pytesseract==0.3.10 pillow -t python

# Zip the files separately and upload as layers
Compress-Archive -Path .\layers\tflite\python\* -DestinationPath .\lambda_tflite_layer.zip
Compress-Archive -Path layers\numpy\python\* -DestinationPath layers\numpy.zip
Compress-Archive -Path layers\pillow\python\* -DestinationPath layers\pillow.zip
Compress-Archive -Path layers\opencv\python\* -DestinationPath layers\opencv.zip
Compress-Archive -Path .\layers\pytesseract\python\* -DestinationPath .\lambda_pytesseract_layer.zip

```

### Model Preparation

The MobileNet v2 model is used for object recognition:

1. Download the pre-trained MobileNet v2 TFLite model
2. Create a `labels.txt` file with class names (with bird species focus)
3. Deploy the model and labels to the Lambda environment

### Configuration

Lambda function requires specific configuration for TensorFlow Lite:

1. Memory: At least 1024MB
2. Timeout: At least 30 seconds
3. Layers: TensorFlow Lite, NumPy, Pillow, and OpenCV layers

## OCR Implementation

### Architecture

The OCR implementation uses Tesseract to extract visible text from images and videos:

1. The system detects if the file is an image or video based on its signature
2. For images, Tesseract OCR extracts all visible text
3. For videos, frames are sampled and OCR is applied to each frame
4. Text detections are deduplicated to avoid counting the same text multiple times
5. Extracted text is formatted as tags with counts
6. These tags are used to query the DynamoDB database

### Key Components

1. **TextDetection Class**: Represents a text detection with confidence and position
2. **Image Processing**: Includes preprocessing steps to improve OCR accuracy
3. **Video Frame Sampling**: Extracts frames from videos at optimal intervals
4. **Deduplication Logic**: Removes duplicate text detections using similarity and spatial metrics
5. **Tag Formatting**: Converts detections to tag counts for DynamoDB queries

### Dependencies

```
pytesseract==0.3.10  # Tesseract OCR Python wrapper
pillow==9.5.0        # For image processing
numpy==1.21.6        # For array operations
opencv-python-headless==4.6.0.66  # For video processing
```

### Lambda Layer Creation

Tesseract and its dependencies are packaged as Lambda Layers:

```bash
# Create Tesseract layer with binary and Python wrapper
docker run -it --rm -v ${PWD}/layers/tesseract:/var/task amazonlinux:2 bash -c "
    yum install -y gcc gcc-c++ make wget python3-devel libjpeg-devel zlib-devel &&
    yum install -y autoconf automake libtool &&
    mkdir -p /opt/tesseract &&
    
    # Install Leptonica
    wget http://www.leptonica.org/source/leptonica-1.82.0.tar.gz &&
    tar -xzf leptonica-1.82.0.tar.gz &&
    cd leptonica-1.82.0 &&
    ./configure --prefix=/opt/tesseract &&
    make &&
    make install &&
    cd .. &&
    
    # Install Tesseract
    wget https://github.com/tesseract-ocr/tesseract/archive/refs/tags/5.2.0.tar.gz &&
    tar -xzf 5.2.0.tar.gz &&
    cd tesseract-5.2.0 &&
    ./autogen.sh &&
    PKG_CONFIG_PATH=/opt/tesseract/lib/pkgconfig ./configure --prefix=/opt/tesseract --with-extra-libraries=/opt/tesseract/lib &&
    make &&
    make install &&
    cd .. &&
    
    # Install language data
    mkdir -p /opt/tesseract/share/tessdata &&
    wget https://github.com/tesseract-ocr/tessdata_best/raw/main/eng.traineddata -O /opt/tesseract/share/tessdata/eng.traineddata &&
    
    # Install Python wrapper
    pip3 install pytesseract==0.3.10 -t /opt/python &&
    
    # Prepare layer structure
    mkdir -p /opt/python/tesseract_layer &&
    cp -r /opt/tesseract/* /opt/python/tesseract_layer/ &&
    cd /opt &&
    zip -r /var/task/lambda_pytesseract_layer.zip python tesseract
"

# Upload as Lambda layer
aws lambda publish-layer-version \
    --layer-name tesseract-ocr-layer \
    --description "Tesseract OCR with Python wrapper" \
    --zip-file fileb://lambda_pytesseract_layer.zip \
    --compatible-runtimes python3.8 python3.9
```

### Text Detection Process

1. **Image Preprocessing**: Converts to grayscale, applies blur and thresholding
2. **OCR Application**: Uses Tesseract with optimal configuration for tag detection
3. **Confidence Filtering**: Removes low-confidence detections
4. **Spatial Tracking**: In videos, tracks text across frames to avoid duplicates
5. **Text Cleaning**: Normalizes text by removing special characters and standardizing format

## Deployment Guide

### TensorFlow Lite Deployment

1. Create and upload the required Lambda layers:
   - TensorFlow Lite runtime
   - NumPy
   - Pillow
   - OpenCV

2. Download and prepare the MobileNet v2 model:
   ```bash
   # Use the provided download_mobilev2.sh script
   ./download_mobilev2.sh
   ```

3. Configure the Lambda function:
   ```bash
   aws lambda update-function-configuration \
       --function-name your-lambda-function \
       --memory-size 1024 \
       --timeout 30 \
       --layers arn:aws:lambda:region:account-id:layer:tensorflow-lite-layer:1 \
                arn:aws:lambda:region:account-id:layer:numpy-layer:1 \
                arn:aws:lambda:region:account-id:layer:pillow-layer:1 \
                arn:aws:lambda:region:account-id:layer:opencv-layer:1
   ```

### OCR Deployment

1. Create and upload the Tesseract OCR Lambda layer:
   ```bash
   aws lambda publish-layer-version \
       --layer-name tesseract-ocr-layer \
       --description "Tesseract OCR with Python wrapper" \
       --zip-file fileb://lambda_pytesseract_layer.zip \
       --compatible-runtimes python3.8 python3.9
   ```

2. Configure the Lambda function:
   ```bash
   aws lambda update-function-configuration \
       --function-name your-lambda-function \
       --memory-size 1024 \
       --timeout 30 \
       --layers arn:aws:lambda:region:account-id:layer:tesseract-ocr-layer:1 \
                arn:aws:lambda:region:account-id:layer:numpy-layer:1 \
                arn:aws:lambda:region:account-id:layer:pillow-layer:1 \
                arn:aws:lambda:region:account-id:layer:opencv-layer:1
   ```

3. Ensure the environment variables are set:
   ```bash
   aws lambda update-function-configuration \
       --function-name your-lambda-function \
       --environment "Variables={TESSERACT_PATH=/opt/tesseract/bin/tesseract,TESSDATA_PREFIX=/opt/tesseract/share/tessdata}"
   ```

## Testing and Troubleshooting

### Local Testing

#### TensorFlow Lite Testing

python -m pytest .\queries\test\test_ocr_utils.py 
python -m pytest .\queries\test\test_query_by_file.py


1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Download the model:
   ```bash
   ./download_mobilev2.sh
   ```

3. Create a test script:
   ```python
   import base64
   from module.query_by_file import extract_tags_from_file

   # Load a test image
   with open("test_image.jpg", "rb") as f:
       image_data = f.read()
   
   # Extract tags
   tags = extract_tags_from_file(image_data)
   print(tags)
   ```

#### OCR Testing

1. Ensure Tesseract is installed on your local machine:
   ```bash
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr
   
   # macOS
   brew install tesseract
   
   # Windows
   # Download and install from https://github.com/UB-Mannheim/tesseract/wiki
   ```

2. Create a test script:
   ```python
   import module.ocr_utils as ocr_utils

   # Load a test image
   with open("test_image.jpg", "rb") as f:
       image_data = f.read()
   
   # Extract tags
   tags = ocr_utils.extract_tags_from_image_file(image_data)
   print(tags)
   ```

### Common Issues and Solutions

#### TensorFlow Lite Issues

1. **Model Not Found**: Ensure the model path is correct and the model is downloaded
2. **Memory Errors**: Increase Lambda memory allocation
3. **Timeout Errors**: Increase Lambda timeout for video processing

#### OCR Issues

1. **Tesseract Path**: Ensure the Tesseract binary path is correct
2. **Text Not Detected**: Adjust preprocessing parameters or Tesseract configuration
3. **False Positives**: Adjust confidence threshold in the code
4. **Slow Video Processing**: Adjust sampling rate or maximum frames parameter

## Comparison and Use Cases

### TensorFlow Lite Approach

**Advantages:**
- Recognizes objects in images without visible text
- Works well for nature photography and wildlife identification
- Can identify multiple object classes simultaneously

**Best Use Cases:**
- Nature photography with birds, animals, or landscapes
- General object recognition tasks
- When text is not visible in the media

### OCR Approach

**Advantages:**
- Extracts actual text visible in the images/videos
- Works well with labeled media like diagrams or captioned photos
- More efficient for text-heavy content

**Best Use Cases:**
- Media with visible labels, captions, or text overlays
- Documents, screenshots, or instructional media
- When specific text needs to be extracted and matched

### Decision Matrix

| Factor | TensorFlow Lite | OCR |
|--------|-----------------|-----|
| Text in media | Not required | Required |
| Processing speed | Slower | Faster |
| Memory usage | Higher | Lower |
| Accuracy for objects | High | N/A |
| Accuracy for text | N/A | High |
| Layer size | Larger | Smaller |

Choose the appropriate implementation based on your specific use case and the nature of your media files.
