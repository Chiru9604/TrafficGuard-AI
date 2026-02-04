from ultralytics import YOLO
import numpy as np
import cv2
from .config import MODEL_PATH, CONFIDENCE_THRESHOLD, CLASS_MAPPING, CLASS_NAMES

class YOLOAnalyzer:
    def __init__(self):
        # Load model
        # If the model file doesn't exist locally, ultralytics will download standard yolov8n.pt
        try:
            self.model = YOLO(MODEL_PATH)
        except Exception as e:
            print(f"Error loading model {MODEL_PATH}: {e}")
            raise e
        
        # Check if 'helmet' is in model classes
        self.model_classes = self.model.names
        self.has_helmet_class = any("helmet" in name.lower() for name in self.model_classes.values())
        if not self.has_helmet_class:
            print("WARNING: 'helmet' class not found in loaded model. 'No Helmet' detection will likely flag all riders.")

    def detect(self, image):
        """
        Run inference on an image.
        Args:
            image: numpy array (BGR)
        Returns:
            List of dictionaries: {'box': [x1,y1,x2,y2], 'class': str, 'conf': float, 'id': int}
        """
        results = self.model(image, verbose=False)
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                conf = float(box.conf[0])
                cls_id = int(box.cls[0])
                
                if conf < CONFIDENCE_THRESHOLD:
                    continue
                
                # Get class name from model names or fallback to mapping
                class_name = self.model_classes.get(cls_id, "unknown")
                
                # Normalize class name to our standard keys if possible
                # e.g., if model says "Motorbike", map to "motorcycle"
                # For standard YOLO (COCO), it returns 'motorcycle', 'person', etc.
                
                detections.append({
                    'box': [x1, y1, x2, y2],
                    'class': class_name,
                    'conf': conf,
                    'class_id': cls_id
                })
                
        return detections
