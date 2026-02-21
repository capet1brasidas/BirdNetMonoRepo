
import base64
import json
import logging

import cv2 as cv
import numpy as np
import requests
from ultralytics import YOLO

POST_API_URL = "https://d32mqshkvl.execute-api.ap-southeast-2.amazonaws.com/queries01/search-by-tags"
log = logging.getLogger()
log.setLevel(logging.INFO)

def handler(event, context):
    log.info("EVENT:")
    log.info(json.dumps(event))

    log.info("event:", event)
    
    body_raw = event.get("body", {})

    if isinstance(body_raw, str):
        try:
            body = json.loads(body_raw)
        except json.JSONDecodeError:
            log.error("Failed to decode body as JSON string")
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Invalid JSON format in request body."})
            }
    elif isinstance(body_raw, dict):
        body = body_raw
    else:
        log.error(f"Unsupported body type: {type(body_raw)}")
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Unsupported request body format."})
        }


    # body = json.loads(event["body"])
    base64_image = body["image"]

    # Decode base64 image
    image_data = base64.b64decode(base64_image)
    image = cv.imdecode(np.frombuffer(image_data, np.uint8), cv.IMREAD_COLOR)

    model = YOLO("./model.pt")
    class_dict = model.names

    results = model(image, conf=0.5)[0]
    detections = results.boxes.cls.cpu().numpy().astype(int)
    bird_labels = [class_dict[i] for i in detections]

    bird_counts = {}
    for label in bird_labels:
        bird_counts[label] = bird_counts.get(label, 0) + 1

    # Call search-by-tags internal API
    response = requests.post(
        POST_API_URL,
        json=bird_counts,
        headers={"Content-Type": "application/json"}
    )

    if response.status_code == 200:
        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*",
                        "Access-Control-Allow-Methods": "OPTIONS,POST",
                        "Access-Control-Allow-Headers": "Content-Type"},
            "body": response.text
        }
    else:
        return {
            "statusCode": response.status_code,
            "body": f"Tag detection succeeded but search failed: {response.text}"
        }
