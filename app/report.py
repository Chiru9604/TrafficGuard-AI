from fpdf import FPDF
import os
import tempfile

class PDFReportGenerator(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=15)
        self.add_page()
        self.set_font("Arial", size=12)

    def header(self):
        self.set_font("Arial", "B", 16)
        self.cell(0, 10, "Traffic Violation Report", ln=True, align="C")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def add_violation_details(self, violations, total_fine):
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, "Detected Violations:", ln=True)
        self.set_font("Arial", size=11)
        
        for idx, vio in enumerate(violations, 1):
            self.cell(0, 10, f"{idx}. {vio['violation_type']}", ln=True)
            self.set_font("Arial", size=10)
            self.multi_cell(0, 6, f"   Explanation: {vio['explanation']}")
            self.cell(0, 6, f"   Confidence: {vio['confidence']:.2f}", ln=True)
            self.cell(0, 6, f"   Fine: {vio['penalty']} INR", ln=True)
            self.ln(5)
            self.set_font("Arial", size=11)

        self.ln(5)
        self.set_font("Arial", "B", 12)
        self.cell(0, 10, f"Total Fine Amount: {total_fine} INR", ln=True)

    def add_image(self, image_path):
        # Resize logic is handled by FPDF usually, but we ensure it fits width
        self.image(image_path, x=10, y=None, w=190)
        self.ln(10)

def generate_pdf_report(image_path, violations, total_fine, output_path):
    pdf = PDFReportGenerator()
    
    # Add Image
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "Evidence Image:", ln=True)
    pdf.add_image(image_path)
    pdf.ln(10)
    
    # Add Details
    pdf.add_violation_details(violations, total_fine)
    
    pdf.output(output_path)
    return output_path
