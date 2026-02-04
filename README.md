# 🚦 TrafficGuard AI: Automated Violation Detection System

**TrafficGuard AI** is a robust computer vision system designed to automate traffic law enforcement. Unlike traditional systems that rely solely on object detection, this project uses a **Hybrid AI Pipeline** combining **YOLOv8** for localization and **Vision-Language Models (VQA)** for complex reasoning.

## 🚀 Key Features

*   **Hybrid AI Architecture**:
    *   **YOLOv8**: Detects vehicles, persons, and traffic lights in real-time.
    *   **ViLT (Vision-and-Language Transformer)**: Acts as a verifier. It answers natural language questions like *"Is the person wearing a helmet?"* or *"How many people are on the bike?"* to reduce false positives.
*   **Multi-Violation Detection**: Capable of detecting multiple violations in a single frame simultaneously:
    *   🚫 **No Helmet** (Verified via VQA)
    *   🛵 **Triple Riding** (Spatial association logic + VQA count verification)
    *   🚦 **Red Light Violation** (Context-aware signal analysis)
*   **Automated Reporting**: Generates a downloadable **PDF Evidence Report** containing the annotated image, violation details, confidence scores, and calculated fines.
*   **Modern Web Interface**: Clean, responsive dashboard built with **React**, **Vite**, and **Tailwind CSS**.

## 🛠️ Tech Stack

### **Backend (Python)**
*   **FastAPI**: High-performance API framework.
*   **YOLOv8 (Ultralytics)**: State-of-the-art object detection.
*   **Hugging Face Transformers (ViLT)**: Visual Question Answering model.
*   **OpenCV & Pillow**: Image processing and annotation.
*   **FPDF**: Dynamic PDF report generation.

### **Frontend (TypeScript)**
*   **React + Vite**: Fast, modern frontend tooling.
*   **Tailwind CSS**: Utility-first styling.
*   **Framer Motion**: Smooth UI animations.
*   **Axios**: API integration.

## 🧠 How It Works

1.  **Input**: User uploads a traffic image via the React dashboard.
2.  **Detection Layer (YOLO)**: The system scans the image to locate motorcycles, riders, and traffic lights.
3.  **Logic Layer (Spatial Analysis)**:
    *   Calculates **IoU (Intersection over Union)** to map riders to specific motorcycles.
    *   Uses relaxed spatial constraints to detect pillion riders even if they aren't perfectly overlapping.
4.  **Verification Layer (VQA)**:
    *   Crops specific regions (e.g., a rider's head).
    *   Asks the VQA model: *"Is this person wearing a helmet?"*
    *   This eliminates the need for training custom "Helmet" datasets.
5.  **Output**: Returns an annotated image and a legal violation report.

## 📸 Screenshots

*(Add your screenshots here)*

## 📦 Installation

### Backend
```bash
cd traffic_violation_system
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📜 License
This project is licensed under the MIT License.
