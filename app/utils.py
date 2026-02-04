import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

def load_image_into_numpy_array(data):
    """
    Convert uploaded image data (bytes) to numpy array (OpenCV format)
    """
    np_img = np.frombuffer(data, np.uint8)
    frame = cv2.imdecode(np_img, cv2.IMREAD_COLOR)
    return frame

def calculate_iou(box1, box2):
    """
    Calculate Intersection over Union (IoU) of two bounding boxes.
    Box format: [x1, y1, x2, y2]
    """
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    intersection_area = max(0, x2 - x1) * max(0, y2 - y1)

    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])

    union_area = box1_area + box2_area - intersection_area

    if union_area == 0:
        return 0
    return intersection_area / union_area

def box_center(box):
    """Return center (x, y) of a box [x1, y1, x2, y2]"""
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)

def is_point_near_box(point, box, threshold=50):
    """Check if a point is within or near a box"""
    x, y = point
    x1, y1, x2, y2 = box
    # Expand box by threshold
    return (x1 - threshold <= x <= x2 + threshold) and \
           (y1 - threshold <= y <= y2 + threshold)

def annotate_image(image, detections, violations):
    """
    Draw bounding boxes and violation text on the image.
    detections: list of dicts
    violations: list of dicts
    """
    # Convert to PIL for better text drawing
    img_pil = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    
    # Draw detections
    for det in detections:
        box = det['box'] # [x1, y1, x2, y2]
        label = f"{det['class']} {det['conf']:.2f}"
        color = "green"
        
        draw.rectangle(box, outline=color, width=3)
        # Draw label background
        text_bbox = draw.textbbox((box[0], box[1]), label)
        draw.rectangle(text_bbox, fill=color)
        draw.text((box[0], box[1]), label, fill="white")

    # Draw violations
    # Violations might not map 1:1 to detections, but usually associate with a main object
    # We will just list them at the top or try to draw near the object if we have ID
    
    y_offset = 10
    for vio in violations:
        text = f"VIOLATION: {vio['violation_type']} (Conf: {vio['confidence']:.2f})"
        
        # If violation has an associated object box, draw red box there
        if 'object_id' in vio:
            # Find the object in detections
            # For simplicity, let's assume violations are just listed at top-left for now
            # OR we can draw a red overlay if we passed the box in violation data
            pass
            
        draw.text((10, y_offset), text, fill="red")
        y_offset += 20

    return cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
