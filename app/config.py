import os

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
PENALTIES_FILE = os.path.join(DATA_DIR, "penalties.json")

# YOLO settings
MODEL_PATH = "yolov8n.pt"  # Using standard YOLOv8 nano model
CONFIDENCE_THRESHOLD = 0.5

# Class ID mapping for YOLOv8 (COCO dataset)
# COCO classes: 0: person, 1: bicycle, 2: car, 3: motorcycle, 9: traffic light
# Note: 'helmet' is NOT in COCO. 
# For this system to work fully, a custom model trained on helmets is recommended.
# We will map 'helmet' to a placeholder ID or assume a custom model is used.
CLASS_MAPPING = {
    0: "person",
    1: "bicycle",
    2: "car",
    3: "motorcycle",
    9: "traffic light",
    # If you have a custom model, update this mapping
    # 80: "helmet" 
}

# Reverse mapping for easy lookup
CLASS_NAMES = {v: k for k, v in CLASS_MAPPING.items()}

# Violation Codes
VIOLATION_NO_HELMET = "NO_HELMET"
VIOLATION_TRIPLE_RIDING = "TRIPLE_RIDING"
VIOLATION_RED_LIGHT = "RED_LIGHT"

# Rule Thresholds
MIN_VIOLATION_CONFIDENCE = 0.75
