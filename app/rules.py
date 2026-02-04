import json
import os
import numpy as np
import cv2
from PIL import Image
from .config import (
    PENALTIES_FILE, VIOLATION_NO_HELMET, VIOLATION_TRIPLE_RIDING, 
    VIOLATION_RED_LIGHT, MIN_VIOLATION_CONFIDENCE
)
from .utils import calculate_iou, box_center

class TrafficViolationEngine:
    def __init__(self, vqa_analyzer=None):
        self.penalties = self._load_penalties()
        self.vqa = vqa_analyzer

    def _load_penalties(self):
        if os.path.exists(PENALTIES_FILE):
            with open(PENALTIES_FILE, 'r') as f:
                return json.load(f)
        return {}

    def _crop_image(self, image, box):
        """Crop numpy image using box [x1, y1, x2, y2]"""
        h, w = image.shape[:2]
        x1, y1, x2, y2 = map(int, box)
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        if x2 <= x1 or y2 <= y1:
            return None
        return image[y1:y2, x1:x2]

    def analyze_violations(self, detections, image_shape, original_image=None):
        """
        Analyze detections to find violations using hybrid YOLO + VQA logic.
        detections: List of dicts from YOLOAnalyzer
        image_shape: (height, width, channels)
        original_image: Full original image (numpy array) required for VQA cropping
        """
        violations = []
        height, width = image_shape[:2]

        # Separate detections by class
        persons = [d for d in detections if d['class'] == 'person']
        motorcycles = [d for d in detections if d['class'] in ['motorcycle', 'motorbike']]
        cars = [d for d in detections if d['class'] == 'car']
        traffic_lights = [d for d in detections if d['class'] == 'traffic light']

        # 1. Triple Riding & No Helmet Logic
        for moto in motorcycles:
            riders = []
            moto_box = moto['box']
            
            # Find riders on this bike
            for person in persons:
                # RELAXED ASSOCIATION LOGIC:
                # 1. IoU check (standard)
                # 2. Check if person bottom center is close to bike box (vertical overlap)
                # 3. Check if person is largely "above" the bike (pillion riders often sit higher)
                
                iou = calculate_iou(person['box'], moto_box)
                p_box = person['box']
                m_box = moto_box
                
                # Center of person
                px, py = box_center(p_box)
                
                # Check if person is horizontally within bike width (expanded slightly)
                horiz_match = (m_box[0] - 50 < px < m_box[2] + 50)
                
                # Check if person bottom is somewhat near bike top/center
                # (Riders sit ON the bike, so their feet/legs are inside or near bike box)
                vert_match = (p_box[3] > m_box[1]) and (p_box[1] < m_box[3])
                
                if iou > 0.05 or (horiz_match and vert_match):
                    riders.append(person)

            # --- VQA ENHANCEMENT: Triple Riding ---
            # Strategy:
            # 1. If YOLO detects >= 3 riders, confirm with VQA.
            # 2. If YOLO detects < 3 riders (e.g. 1 or 2), BUT VQA sees 3+, trust VQA (Recall boost).
            
            is_triple_riding = False
            
            if self.vqa and original_image is not None:
                # Crop the motorcycle area including riders
                # Expand crop to ensure we catch heads of pillion riders
                expanded_box = [
                    max(0, moto_box[0] - 20),
                    max(0, moto_box[1] - 100), # Look up for heads
                    min(width, moto_box[2] + 20),
                    min(height, moto_box[3])
                ]
                moto_crop = self._crop_image(original_image, expanded_box)
                
                if moto_crop is not None:
                    pil_img = Image.fromarray(cv2.cvtColor(moto_crop, cv2.COLOR_BGR2RGB))
                    
                    # Ask explicitly about count
                    answer, conf = self.vqa.ask_question(pil_img, "How many people are riding the motorcycle?")
                    
                    # Check for keywords indicating 3+ people
                    triple_keywords = ['3', 'three', '4', 'four', '5', 'five', 'many', 'family', 'group', 'crowd']
                    
                    if str(answer).lower() in triple_keywords:
                        is_triple_riding = True
                        violations.append({
                            "violation_type": VIOLATION_TRIPLE_RIDING,
                            "confidence": conf,
                            "penalty": self.penalties.get(VIOLATION_TRIPLE_RIDING, 0),
                            "explanation": f"AI Verified: {answer} people detected on the motorcycle.",
                            "objects": [r['box'] for r in riders] + [moto_box]
                        })

            # Fallback to YOLO count if VQA didn't trigger but we have boxes
            if not is_triple_riding and len(riders) >= 3:
                violations.append({
                    "violation_type": VIOLATION_TRIPLE_RIDING,
                    "confidence": 0.8, # Heuristic confidence
                    "penalty": self.penalties.get(VIOLATION_TRIPLE_RIDING, 0),
                    "explanation": f"Detected {len(riders)} persons on a single motorcycle (YOLO Count).",
                    "objects": [r['box'] for r in riders] + [moto_box]
                })

            # --- VQA ENHANCEMENT: No Helmet ---
            for rider in riders:
                # Rule: Check if rider has helmet.
                # Since we don't have a Helmet class, we rely entirely on VQA if available.
                
                if self.vqa and original_image is not None:
                    rider_crop = self._crop_image(original_image, rider['box'])
                    if rider_crop is not None:
                        pil_img = Image.fromarray(cv2.cvtColor(rider_crop, cv2.COLOR_BGR2RGB))
                        answer, conf = self.vqa.ask_question(pil_img, "Is the person wearing a helmet?")
                        
                        if answer in ['no', 'false', 'none']:
                            violations.append({
                                "violation_type": VIOLATION_NO_HELMET,
                                "confidence": conf,
                                "penalty": self.penalties.get(VIOLATION_NO_HELMET, 0),
                                "explanation": f"AI Verification: Rider is NOT wearing a helmet (Confidence: {conf:.2f}).",
                                "objects": [rider['box'], moto_box]
                            })
                else:
                    # Fallback: We can't detect "No Helmet" reliably without VQA or Helmet class.
                    # We skip generating false positives here or use the old weak heuristic.
                    # Let's keep the old heuristic but mark it as "Low Confidence"
                    pass

        # 2. Red Light Violation (VQA)
        if traffic_lights and self.vqa and original_image is not None:
            for tl in traffic_lights:
                tl_crop = self._crop_image(original_image, tl['box'])
                if tl_crop is not None:
                    pil_img = Image.fromarray(cv2.cvtColor(tl_crop, cv2.COLOR_BGR2RGB))
                    answer, conf = self.vqa.ask_question(pil_img, "What color is the traffic light?")
                    
                    if answer in ['red', 'orange'] and conf > 0.5:
                        # Check if there are cars in the scene (simplified crossing logic)
                        if len(cars) > 0 or len(motorcycles) > 0:
                             violations.append({
                                "violation_type": VIOLATION_RED_LIGHT,
                                "confidence": conf,
                                "penalty": self.penalties.get(VIOLATION_RED_LIGHT, 0),
                                "explanation": f"Traffic light is {answer} and vehicles are present.",
                                "objects": [tl['box']]
                            })

        return violations
