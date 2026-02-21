#!/usr/bin/env python
# coding: utf-8

# requirements
# !pip install ultralytics supervision

from ultralytics import YOLO
import supervision as sv
import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt
import os
import requests
import boto3
from urllib.parse import unquote_plus
from datetime import datetime

BIRD_TAG_DYNAMODB_TABLE = "birdtag-tags"
SNS_TOPIC = "arn:aws:sns:ap-southeast-2:766932388212:crow_detection"
TAGGED_FOLDER = "tageds"


def handler(event, context):
    s3_client = boto3.client('s3')
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(BIRD_TAG_DYNAMODB_TABLE)

    detection_time = datetime.utcnow().isoformat()

    model = YOLO("./model.pt")
    class_dict = model.names

    record = event['Records'][0]
    # Check if the event is coming from SNS and parse the message
    if 'Sns' in record:
        import json
        message = json.loads(record['Sns']['Message'])
        record = message['Records'][0]
    bucket_name = record['s3']['bucket']['name']
    object_key = unquote_plus(record['s3']['object']['key'])

    # Extract filename
    prefix_to_remove = 'originals/'
    file_name = object_key[len(prefix_to_remove):] if object_key.startswith(prefix_to_remove) else os.path.basename(object_key)

    # Load image
    response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
    image_data = response['Body'].read()
    image = cv.imdecode(np.frombuffer(image_data, np.uint8), cv.IMREAD_COLOR)

    # Get image dimensions
    h, w = image.shape[:2]

    # Calculate optimal thickness for boxes and text based on image resolution
    thickness = sv.calculate_optimal_line_thickness(resolution_wh=(w, h))
    text_scale = sv.calculate_optimal_text_scale(resolution_wh=(w, h))

    # Set up color palette for annotations
    color_palette = sv.ColorPalette.from_matplotlib('magma', 10)

    # Create box and label annotators
    box_annotator = sv.BoxAnnotator(thickness=thickness, color=color_palette)
    label_annotator = sv.LabelAnnotator(color=color_palette, text_scale=text_scale,
                                        text_thickness=thickness,
                                        text_position=sv.Position.TOP_LEFT)

    print(f"Running detection on: {file_name}")
    try:
        results = model(image, conf=0.5)[0]
        print(f"Detection results raw output: {results}")
        print(f"Available attributes: {dir(results)}")
        print(f"Boxes: {results.boxes}")
    except Exception as e:
        print(f"Detection failed: {e}")
        raise
    detections = results.boxes.cls.cpu().numpy().astype(int)
    image_detections = sv.Detections.from_ultralytics(results)
    bird_labels = [class_dict[i] for i in detections]
    bird_counts = {}
    # Create labels for the detected objects
    class_ids = results.boxes.cls.cpu().numpy().astype(int)
    confidences = results.boxes.conf.cpu().numpy()

    labels = [f"{class_dict[cls]} {conf * 100:.2f}%" for cls, conf in zip(class_ids, confidences)]
    # Annotate the image with boxes and labels
    box_annotator.annotate(image, detections=image_detections)
    label_annotator.annotate(image, detections=image_detections, labels=labels)

    for label in bird_labels:
        bird_counts[label] = bird_counts.get(label, 0) + 1

    if '.' in file_name:
        name_part, ext = file_name.rsplit('.', 1)
        tagged_file_name = f"{name_part}_tagged.{ext}"
    else:
        tagged_file_name = f'{file_name}_tagged.jpg'


    tagged_key = f'{TAGGED_FOLDER}/{tagged_file_name}'

    # Convert image to JPEG bytes
    success, encoded_image = cv.imencode('.jpg', image)
    if not success:
        raise ValueError("Image encoding failed.")
    image_bytes = encoded_image.tobytes()

    s3_client.put_object(
        Bucket=bucket_name,
        Key=tagged_key,
        Body=image_bytes,
        ContentType="image/jpeg"
    )

    original_file_url = f"s3://{bucket_name}/{object_key}"
    tagged_file_url = f"s3://{bucket_name}/{tagged_key}"

    for species, count in bird_counts.items():
        # Publish to SNS if a crow is detected
        if species.lower() == "crow":
            sns_client = boto3.client('sns')
            sns_client.publish(
                TopicArn=SNS_TOPIC,
                Subject="Crow Detected",
                Message=f"Crow detected in image {file_name} at {detection_time}.\nOriginal Image: {original_file_url}\nTagged Image: {tagged_file_url}"
            )
        item = {
            'file_id': file_name,
            'tag': species,
            'count': count
        }
        table.put_item(Item=item)

    return {
        "statusCode": 200,
        "body": f"Detection complete. Detected: {bird_counts}"
    }

