import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, ArrowRight, ArrowLeft } from 'lucide-react';

interface CaseFirUploadProps {
  onComplete: (firData: FirData) => void;
}

export interface FirData {
  file: File;
  caseNumber?: string;
  investigator?: string;
  date?: string;
}

/**
 * Case FIR Upload Component - Step 1 of 2
 * Allows uploading FIR document (PDF/DOCX) with optional case metadata
 */
const CaseFirUpload: React.FC<CaseFirUploadProps> = ({ onComplete }) => {
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const [file, setFile] = useState<File | null>(null);
  const [caseNumber, setCaseNumber] = useState('');
  const [investigator, setInvestigator] = useState('');
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState('');

  const acceptedFormats = ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/msword'];

  const handleFileSelect = (selectedFile: File) => {
    setError('');
    
    if (!acceptedFormats.includes(selectedFile.type)) {
      setError('Please upload a PDF or DOCX file');
      return;
    }

    setFile(selectedFile);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) {
      handleFileSelect(droppedFile);
    }
  };

  const handleNext = () => {
    if (file && caseNumber.trim() && investigator.trim()) {
      // Save investigator name as requested
      localStorage.setItem('investigator_name', investigator.trim());
      
      onComplete({
        file,
        caseNumber: caseNumber.trim() || undefined,
        investigator: investigator.trim() || undefined,
        date: date || undefined,
      });
    }
  };

  return (
    <div 
      className="min-h-screen bg-black text-white"
      style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
    >
      {/* Header */}
      <div className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => navigate('/home')}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </button>
          <div className="text-sm text-gray-500">Step 1 of 2</div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-6 py-12">
        {/* Title */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold mb-2" style={{ fontFamily: 'Oswald, sans-serif' }}>
            CREATE NEW CASE
          </h1>
          <p className="text-gray-400 text-sm tracking-wider uppercase">
            Step 1: Upload FIR Document
          </p>
        </div>

        {/* FIR Upload Zone */}
        <div className="mb-8">
          <div
            onDrop={handleDrop}
            onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onClick={() => fileInputRef.current?.click()}
            className={`
              relative border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
              transition-all duration-300
              ${isDragging 
                ? 'border-red-500 bg-red-500/10' 
                : file 
                  ? 'border-green-500 bg-green-500/5' 
                  : 'border-gray-700 bg-gray-900/50 hover:border-red-500/50 hover:bg-gray-900'
              }
            `}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.docx,.doc"
              onChange={(e) => {
                const selectedFile = e.target.files?.[0];
                if (selectedFile) handleFileSelect(selectedFile);
              }}
              className="hidden"
            />

            {file ? (
              <div className="flex flex-col items-center gap-3">
                <FileText className="w-16 h-16 text-green-500" />
                <div>
                  <p className="text-lg font-semibold text-green-500">{file.name}</p>
                  <p className="text-sm text-gray-400">
                    {(file.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
                <p className="text-xs text-gray-500">Click to change file</p>
              </div>
            ) : (
              <div className="flex flex-col items-center gap-3">
                <Upload className="w-16 h-16 text-gray-600" />
                <div>
                  <p className="text-lg font-semibold text-gray-300">
                    Upload FIR Document
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    Drag & Drop or Click to Browse
                  </p>
                </div>
                <p className="text-xs text-gray-600 mt-2">
                  Supported: PDF, DOCX
                </p>
              </div>
            )}
          </div>

          {error && (
            <p className="text-red-500 text-sm mt-2 text-center">{error}</p>
          )}
        </div>

        {/* Case Details Form */}
        <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-6 mb-8">
          <h3 className="text-lg font-semibold mb-4 text-gray-300">
            Case Details
          </h3>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Case Number *
              </label>
              <input
                type="text"
                value={caseNumber}
                onChange={(e) => setCaseNumber(e.target.value)}
                placeholder="e.g., CASE-2026-001"
                className="w-full bg-gray-900 border border-gray-700 rounded px-4 py-2 text-white placeholder-gray-600 focus:outline-none focus:border-red-500 transition-colors"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Investigator Name *
              </label>
              <input
                type="text"
                value={investigator}
                onChange={(e) => setInvestigator(e.target.value)}
                placeholder="e.g., Det. John Smith"
                className="w-full bg-gray-900 border border-gray-700 rounded px-4 py-2 text-white placeholder-gray-600 focus:outline-none focus:border-red-500 transition-colors"
              />
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-2">
                Date
              </label>
              <input
                type="date"
                value={date}
                onChange={(e) => setDate(e.target.value)}
                className="w-full bg-gray-900 border border-gray-700 rounded px-4 py-2 text-white focus:outline-none focus:border-red-500 transition-colors"
              />
            </div>
          </div>
        </div>

        {/* Next Button */}
        <div className="flex justify-end">
          <button
            onClick={handleNext}
            disabled={!file || !caseNumber.trim() || !investigator.trim()}
            className={`
              flex items-center gap-2 px-8 py-3 rounded-lg font-semibold
              transition-all duration-300
              ${(file && caseNumber.trim() && investigator.trim())
                ? 'bg-red-600 hover:bg-red-700 text-white shadow-lg hover:shadow-red-500/50'
                : 'bg-gray-800 text-gray-600 cursor-not-allowed'
              }
            `}
          >
            NEXT
            <ArrowRight className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default CaseFirUpload;
