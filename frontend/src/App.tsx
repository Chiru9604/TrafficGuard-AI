import { useState } from 'react';
import axios from 'axios';
import { Upload, AlertTriangle, CheckCircle, FileText, Download, ShieldAlert } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { AnalysisResult } from './types';
import clsx from 'clsx';

const API_URL = 'http://127.0.0.1:8000';

function App() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setResult(null);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await axios.post<AnalysisResult>(`${API_URL}/analyze_violation`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setResult(response.data);
    } catch (err) {
      console.error(err);
      if (axios.isAxiosError(err) && err.response) {
        setError(err.response.data.detail || 'Failed to analyze image. Please try again.');
      } else {
        setError('Failed to analyze image. Please try again.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 font-sans text-slate-900">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldAlert className="w-8 h-8 text-red-600" />
            <h1 className="text-xl font-bold tracking-tight text-slate-900">TrafficGuard AI</h1>
          </div>
          <nav>
            <a href="#" className="text-sm font-medium text-slate-500 hover:text-slate-900">Documentation</a>
          </nav>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl font-extrabold tracking-tight text-slate-900 sm:text-5xl mb-4">
            Automated Traffic Violation Detection
          </h2>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            Upload an image to instantly detect violations like no helmet, triple riding, and red light crossings using advanced AI.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-start">
          
          {/* Left Column: Upload */}
          <div className="space-y-6">
            <div className="bg-white rounded-2xl shadow-lg p-6 border border-slate-100">
              <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
                <Upload className="w-5 h-5 text-blue-600" />
                Upload Evidence
              </h3>
              
              <div className="border-2 border-dashed border-slate-300 rounded-xl p-8 text-center hover:bg-slate-50 transition-colors cursor-pointer relative">
                <input 
                  type="file" 
                  accept="image/jpeg, image/png" 
                  onChange={handleFileChange}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                />
                {preview ? (
                  <img src={preview} alt="Preview" className="max-h-64 mx-auto rounded-lg shadow-sm" />
                ) : (
                  <div className="space-y-2">
                    <div className="w-12 h-12 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center mx-auto mb-4">
                      <Upload className="w-6 h-6" />
                    </div>
                    <p className="text-sm font-medium text-slate-900">Click to upload or drag and drop</p>
                    <p className="text-xs text-slate-500">JPG or PNG (max. 10MB)</p>
                  </div>
                )}
              </div>

              {file && (
                <motion.button
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  onClick={handleUpload}
                  disabled={loading}
                  className={clsx(
                    "w-full mt-6 py-3 px-4 rounded-lg font-medium text-white transition-all shadow-md",
                    loading ? "bg-slate-400 cursor-not-allowed" : "bg-blue-600 hover:bg-blue-700 hover:shadow-lg"
                  )}
                >
                  {loading ? 'Analyzing...' : 'Analyze Violation'}
                </motion.button>
              )}

              {error && (
                <div className="mt-4 p-4 bg-red-50 text-red-700 rounded-lg flex items-center gap-2 text-sm">
                  <AlertTriangle className="w-4 h-4" />
                  {error}
                </div>
              )}
            </div>
          </div>

          {/* Right Column: Results */}
          <div className="space-y-6">
            <AnimatePresence mode="wait">
              {result ? (
                <motion.div
                  key="result"
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  className="space-y-6"
                >
                  {/* Summary Card */}
                  <div className="bg-white rounded-2xl shadow-lg p-6 border border-slate-100">
                    <div className="flex items-center justify-between mb-6">
                      <h3 className="text-lg font-semibold flex items-center gap-2">
                        <CheckCircle className="w-5 h-5 text-green-600" />
                        Analysis Complete
                      </h3>
                      <span className="bg-slate-100 text-slate-600 text-xs font-medium px-2.5 py-0.5 rounded-full">
                        ID: {result.request_id.slice(0, 8)}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-4 mb-6">
                      <div className="bg-slate-50 p-4 rounded-xl text-center">
                        <p className="text-sm text-slate-500 mb-1">Violations</p>
                        <p className="text-2xl font-bold text-red-600">{result.violations_count}</p>
                      </div>
                      <div className="bg-slate-50 p-4 rounded-xl text-center">
                        <p className="text-sm text-slate-500 mb-1">Total Fine</p>
                        <p className="text-2xl font-bold text-slate-900">₹{result.total_fine}</p>
                      </div>
                    </div>

                    {/* Annotated Image */}
                    <div className="mb-6">
                      <p className="text-sm font-medium text-slate-700 mb-2">Evidence</p>
                      <div className="rounded-lg overflow-hidden border border-slate-200 shadow-sm">
                         <img 
                           src={`${API_URL}${result.links.annotated_image}`} 
                           alt="Annotated Evidence" 
                           className="w-full h-auto"
                         />
                      </div>
                    </div>

                    {/* Violations List */}
                    <div className="space-y-3">
                      <p className="text-sm font-medium text-slate-700">Detailed Violations</p>
                      {result.violations.map((vio, index) => (
                        <div key={index} className="p-4 bg-red-50 border border-red-100 rounded-lg">
                          <div className="flex justify-between items-start mb-1">
                            <span className="font-semibold text-red-700">{vio.violation_type}</span>
                            <span className="text-sm font-bold text-red-800">₹{vio.penalty}</span>
                          </div>
                          <p className="text-sm text-red-600 mb-2">{vio.explanation}</p>
                          <div className="flex items-center gap-2 text-xs text-red-400">
                            <span>Confidence: {(vio.confidence * 100).toFixed(1)}%</span>
                          </div>
                        </div>
                      ))}
                      {result.violations.length === 0 && (
                        <div className="p-4 bg-green-50 border border-green-100 rounded-lg text-green-700 text-sm">
                          No violations detected.
                        </div>
                      )}
                    </div>

                    {/* Actions */}
                    <div className="mt-6 pt-6 border-t border-slate-100 flex gap-3">
                      <a 
                        href={`${API_URL}${result.links.report_pdf}`}
                        target="_blank"
                        rel="noreferrer"
                        className="flex-1 flex items-center justify-center gap-2 bg-slate-900 text-white py-2.5 px-4 rounded-lg text-sm font-medium hover:bg-slate-800 transition-colors"
                      >
                        <FileText className="w-4 h-4" />
                        Download PDF Report
                      </a>
                      <a 
                        href={`${API_URL}${result.links.annotated_image}`}
                        target="_blank"
                        rel="noreferrer"
                        className="flex items-center justify-center gap-2 bg-white border border-slate-300 text-slate-700 py-2.5 px-4 rounded-lg text-sm font-medium hover:bg-slate-50 transition-colors"
                      >
                        <Download className="w-4 h-4" />
                      </a>
                    </div>
                  </div>
                </motion.div>
              ) : (
                <div className="h-full flex items-center justify-center p-12 bg-slate-100 rounded-2xl border-2 border-dashed border-slate-200 text-slate-400">
                  <div className="text-center">
                    <ShieldAlert className="w-12 h-12 mx-auto mb-3 opacity-50" />
                    <p>Results will appear here</p>
                  </div>
                </div>
              )}
            </AnimatePresence>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
