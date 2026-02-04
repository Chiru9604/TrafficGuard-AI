export interface Violation {
  violation_type: string;
  confidence: number;
  penalty: number;
  explanation: string;
}

export interface AnalysisResult {
  request_id: string;
  detections_count: number;
  violations_count: number;
  violations: Violation[];
  total_fine: number;
  links: {
    annotated_image: string;
    report_pdf: string;
  };
}
