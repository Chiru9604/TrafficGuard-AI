from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import shutil
import os
import cv2
import uuid
from typing import List

from .config import DATA_DIR
from .utils import load_image_into_numpy_array, annotate_image
from .detector import YOLOAnalyzer
from .rules import TrafficViolationEngine
from .report import generate_pdf_report
from .vqa import VQAAnalyzer

app = FastAPI(title="Traffic Violation Detection System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure data directories exist
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
OUTPUT_DIR = os.path.join(DATA_DIR, "outputs")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Initialize modules
try:
    detector = YOLOAnalyzer()
    # Initialize VQA (this might take a moment to download the model on first run)
    vqa_analyzer = VQAAnalyzer()
    rule_engine = TrafficViolationEngine(vqa_analyzer=vqa_analyzer)
except Exception as e:
    print(f"Failed to initialize system: {e}")
    # In production, we might want to exit or handle this gracefully
    pass

@app.get("/")
def home():
    return {"message": "Traffic Violation Detection API is running. Use POST /analyze_violation to upload an image."}

@app.post("/analyze_violation")
async def analyze_violation(file: UploadFile = File(...)):
    # 1. Validate File
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only JPG and PNG allowed.")

    # Generate unique ID for this request
    request_id = str(uuid.uuid4())
    
    # 2. Read and Save Original Image
    try:
        contents = await file.read()
        image = load_image_into_numpy_array(contents)
        
        # Save original
        original_path = os.path.join(UPLOAD_DIR, f"{request_id}_orig.jpg")
        cv2.imwrite(original_path, image)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

    # 3. Object Detection
    detections = detector.detect(image)

    # 4. Violation Analysis
    violations = rule_engine.analyze_violations(detections, image.shape, original_image=image)

    # Calculate Total Fine
    total_fine = sum(v['penalty'] for v in violations)

    # 5. Generate Annotated Image
    annotated_image = annotate_image(image.copy(), detections, violations)
    annotated_path = os.path.join(OUTPUT_DIR, f"{request_id}_annotated.jpg")
    cv2.imwrite(annotated_path, annotated_image)

    # 6. Generate PDF Report
    report_path = os.path.join(OUTPUT_DIR, f"{request_id}_report.pdf")
    generate_pdf_report(annotated_path, violations, total_fine, report_path)

    # 7. Return Response
    return {
        "request_id": request_id,
        "detections_count": len(detections),
        "violations_count": len(violations),
        "violations": violations,
        "total_fine": total_fine,
        "links": {
            "annotated_image": f"/download/{request_id}_annotated.jpg",
            "report_pdf": f"/download/{request_id}_report.pdf"
        }
    }

@app.get("/download/{filename}")
def download_file(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path)

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
