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


def handler(event, context):
    s3_client = boto3.client('s3')
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('BirdTagTable')

    detection_time = datetime.utcnow().isoformat()

    model = YOLO("./model.pt")
    class_dict = model.names

    record = event['Records'][0]
    bucket_name = record['s3']['bucket']['name']
    object_key = unquote_plus(record['s3']['object']['key'])

    # Extract filename
    prefix_to_remove = 'original/'
    file_name = object_key[len(prefix_to_remove):] if object_key.startswith(prefix_to_remove) else os.path.basename(object_key)

    # Load image
    response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
    image_data = response['Body'].read()
    image = cv.imdecode(np.frombuffer(image_data, np.uint8), cv.IMREAD_COLOR)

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
    bird_labels = [class_dict[i] for i in detections]
    bird_counts = {}



    for label in bird_labels:
        bird_counts[label] = bird_counts.get(label, 0) + 1



    tagged_file_name = f'{file_name}_tagged.jpg'
    tagged_key = f'tagged_image/{tagged_file_name}'
    s3_client.put_object(
        Bucket=bucket_name,
        Key=tagged_key,
        Body=image,
        ContentType="image/jpeg"
    )

    original_file_url = f"s3://{bucket_name}/{object_key}"
    tagged_file_url = f"s3://{bucket_name}/{tagged_key}"

    for species, count in bird_counts.items():
        item = {
            'original_file_url': original_file_url,
            'bird_species': species,
            'bird_count': count,
            'tagged_file_url': tagged_file_url,
            'detection_time': detection_time
        }
        table.put_item(Item=item)

    return {
        "statusCode": 200,
        "body": f"Detection complete. Detected: {bird_counts}"
    }

