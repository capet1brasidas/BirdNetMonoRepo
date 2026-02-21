
import base64
import json

import cv2 as cv
import numpy as np
import requests
from ultralytics import YOLO


POST_API_URL = "https://d32mqshkvl.execute-api.ap-southeast-2.amazonaws.com/queries01/search-by-tags"


def detect():
    with open("test_images/crows_1.jpg", "rb") as image_file:
        base64_image = base64.b64encode(image_file.read()).decode("utf-8")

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
            "headers": {"Content-Type": "application/json"},
            "body": response.text
        }
    else:
        return {
            "statusCode": response.status_code,
            "body": f"Tag detection succeeded but search failed: {response.text}"
        }

if __name__ == "__main__":
    print(detect())
