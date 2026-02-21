from ultralytics import YOLO
import supervision as sv
import cv2 as cv
import numpy as np
import matplotlib.pyplot as plt
import os
import requests
import boto3
from datetime import datetime

DYNAMODB_TABLE = "birdtag-tags"
SNS_TOPIC = "arn:aws:sns:ap-southeast-2:766932388212:crow_detection"
TAGGED_FOLDER = "tageds"

def video_prediction(video_path, bucket_name:str, result_filename=None, save_dir="./video_prediction_results", confidence=0.5,
                     model="./model.pt", ):
    """
    Function to make predictions on video frames using a trained YOLO model and display the video with annotations.

    Parameters:
        video_path (str): Path to the video file.
        save_video (bool): If True, saves the video with annotations. Default is False.
        filename (str): The name of the output file where the video will be saved if save_video is True.
    """
    try:
        # Load video info and extract width, height, and frames per second (fps)
        video_info = sv.VideoInfo.from_video_path(video_path=video_path)
        w, h, fps = int(video_info.width), int(video_info.height), int(video_info.fps)

        # Calculate the optimal thickness for annotations and text scale based on video resolution
        thickness = sv.calculate_optimal_line_thickness(resolution_wh=video_info.resolution_wh)
        text_scale = sv.calculate_optimal_text_scale(resolution_wh=video_info.resolution_wh)

        # Initialize YOLO model, tracker, and color lookup for annotations
        box_annotator = sv.BoxAnnotator(thickness=thickness, color_lookup=sv.ColorLookup.TRACK)
        label_annotator = sv.LabelAnnotator(text_scale=text_scale, text_thickness=thickness,
                                            text_position=sv.Position.TOP_LEFT,
                                            color_lookup=sv.ColorLookup.TRACK)

        model = YOLO(model)  # Load your custom-trained YOLO model
        tracker = sv.ByteTrack(frame_rate=fps)  # Initialize the tracker with the video's frame rate
        class_dict = model.names  # Get the class labels from the model

        # Directory to save the video with annotations, if required

        if result_filename:
            os.makedirs(save_dir, exist_ok=True)  # Ensure save directory exists
            save_path = os.path.join(save_dir, result_filename)
            out = cv.VideoWriter(save_path, cv.VideoWriter_fourcc(*"XVID"), fps, (w, h))  # Initialize video writer
        else:
            print("Result filename is required to save the video file.")
            return

        species_max_count = {}
        crow_alert_sent = False

        # Capture the video from the given path
        cap = cv.VideoCapture(video_path)
        if not cap.isOpened():
            raise Exception("Error: couldn't open the video!")

        # Process the video frame by frame
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:  # End of the video
                break

            # Make predictions on the current frame using the YOLO model
            result = model(frame)[0]
            detections = sv.Detections.from_ultralytics(result)  # Convert model output to Detections format
            detections = tracker.update_with_detections(detections=detections)  # Track detected objects

            # Filter detections based on confidence
            if detections.tracker_id is not None:
                detections = detections[
                    (detections.confidence > confidence)]  # Keep detections with confidence greater than a threashold


                dynamodb = boto3.resource('dynamodb')
                table = dynamodb.Table(DYNAMODB_TABLE)  # replace with your actual table name
                timestamp = datetime.utcnow().isoformat()

                for cls_id in detections.class_id:
                    species = class_dict[cls_id]
                    count = sum(1 for cls_id_ in detections.class_id if class_dict[cls_id_] == species)
                    if species not in species_max_count or count > species_max_count[species]['count']:
                        species_max_count[species] = {
                            'count': count,
                            'timestamp': timestamp,
                            'video_path': video_path,
                            'result_filename': result_filename
                        }

                # Generate labels for tracked objects
                labels_0 = [f"#{trk_id} {class_dict[cls_id]} {conf * 100:.2f}%"
                            for trk_id, cls_id, conf in zip(
                        detections.tracker_id, detections.class_id, detections.confidence)]

                labels_1 = [f"{class_dict[cls_id]} {conf * 100:.2f}%" for cls_id, conf in zip(
                    detections.class_id, detections.confidence)]

                if not crow_alert_sent:
                    for cls_id in detections.class_id:
                        if class_dict[cls_id].lower() == "crow":
                            sns_client = boto3.client('sns')
                            sns_client.publish(
                                TopicArn= SNS_TOPIC,
                                Subject="Crow Detected",
                                Message=f"Crow detected in video {os.path.basename(video_path)} at {timestamp}."
                            )
                            crow_alert_sent = True
                            break

                # Annotate the frame with bounding boxes and labels
                box_annotator.annotate(frame, detections=detections)
                label_annotator.annotate(frame, detections=detections, labels=labels_1)

            # Save the annotated frame to the output video file if save_video is True
            if result_filename:
                out.write(frame)

        if species_max_count:
            dynamodb = boto3.resource('dynamodb')
            table = dynamodb.Table(DYNAMODB_TABLE)
            for species, data in species_max_count.items():
                item = {
                    'file_id':os.path.basename(data['video_path']),
                    'tag': species,
                    'count': data['count'],
                }
                table.put_item(Item=item)

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        # Release resources
        cap.release()
        if result_filename:
            out.release()
        print("Video processing complete, Released resources.")
