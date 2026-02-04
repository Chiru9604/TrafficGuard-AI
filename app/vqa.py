from transformers import ViltProcessor, ViltForQuestionAnswering
from PIL import Image
import torch

class VQAAnalyzer:
    def __init__(self):
        print("Loading VQA Model (ViLT)...")
        self.processor = ViltProcessor.from_pretrained("dandelin/vilt-b32-finetuned-vqa")
        self.model = ViltForQuestionAnswering.from_pretrained("dandelin/vilt-b32-finetuned-vqa")
        self.model.eval()
        print("VQA Model Loaded.")

    def ask_question(self, image, question):
        try:
            # Check if image is path or PIL Image
            if isinstance(image, str):
                image = Image.open(image).convert("RGB")
            
            encoding = self.processor(image, question, return_tensors="pt")

            with torch.no_grad():
                outputs = self.model(**encoding)
            
            logits = outputs.logits
            idx = logits.argmax(-1).item()
            answer = self.model.config.id2label[idx]
            
            # Get confidence
            confidence = torch.softmax(logits, dim=1)[0, idx].item()
            
            return answer, confidence
        except Exception as e:
            print(f"VQA Error: {e}")
            return "unknown", 0.0
