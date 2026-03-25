import React, { useState, useRef } from 'react';
import { HardDrive, ArrowLeft, X, Check } from 'lucide-react';
import { FirData } from './case-fir-upload';

interface CaseEvidenceUploadProps {
  firData: FirData;
  onBack: () => void;
  onComplete: (files: File[]) => void;
}

interface UploadFile {
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'completed' | 'error';
  error?: string;
}

/**
 * Case Evidence Upload Component - Step 2 of 2
 * Allows uploading multiple disk images (RAW, DD, E01, IMG, ISO, BIN, DMG)
 */
const CaseEvidenceUpload: React.FC<CaseEvidenceUploadProps> = ({ firData, onBack, onComplete }) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  
  const [files, setFiles] = useState<UploadFile[]>([]);
  const [isDragging, setIsDragging] = useState(false);

  const acceptedFormats = [
    '.raw', '.dd', '.e01', '.img', '.iso', '.bin', '.dmg',
    'application/octet-stream', 'application/x-raw-disk-image'
  ];

  const isValidFile = (file: File): boolean => {
    const extension = '.' + file.name.split('.').pop()?.toLowerCase();
    return acceptedFormats.some(format => 
      format.startsWith('.') ? extension === format : file.type === format
    );
  };

  const handleFilesSelect = (selectedFiles: FileList | File[]) => {
    const filesArray = Array.from(selectedFiles);
    const validFiles = filesArray.filter(file => isValidFile(file));
    
    const newFiles: UploadFile[] = validFiles.map(file => ({
      file,
      progress: 100, // Simulated - in real app this would be actual upload progress
      status: 'completed',
    }));

    setFiles(prev => [...prev, ...newFiles]);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    
    if (e.dataTransfer.files.length > 0) {
      handleFilesSelect(e.dataTransfer.files);
    }
  };

  const removeFile = (index: number) => {
    setFiles(prev => prev.filter((_, i) => i !== index));
  };

  const handleStartAnalysis = () => {
    const completedFiles = files
      .filter(f => f.status === 'completed')
      .map(f => f.file);
    
    if (completedFiles.length > 0) {
      onComplete(completedFiles);
    }
  };

  const totalSize = files.reduce((sum, f) => sum + f.file.size, 0);
  const hasCompletedFiles = files.some(f => f.status === 'completed');

  return (
    <div 
      className="min-h-screen bg-black text-white"
      style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
    >
      {/* Header */}
      <div className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm">
        <div className="max-w-4xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={onBack}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to FIR Upload
          </button>
          <div className="text-sm text-gray-500">Step 2 of 2</div>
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
            Step 2: Upload Disk Images
          </p>
        </div>

        {/* Case Info Summary */}
        <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-4 mb-8">
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-4">
              <span className="text-gray-400">FIR:</span>
              <span className="text-white">{firData.file.name}</span>
            </div>
            {firData.caseNumber && (
              <div className="flex items-center gap-2">
                <span className="text-gray-400">Case:</span>
                <span className="text-white">{firData.caseNumber}</span>
              </div>
            )}
          </div>
        </div>

        {/* Evidence Upload Zone */}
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
                : 'border-gray-700 bg-gray-900/50 hover:border-red-500/50 hover:bg-gray-900'
              }
            `}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".raw,.dd,.e01,.img,.iso,.bin,.dmg"
              multiple
              onChange={(e) => {
                if (e.target.files) handleFilesSelect(e.target.files);
              }}
              className="hidden"
            />

            <div className="flex flex-col items-center gap-3">
              <HardDrive className="w-16 h-16 text-gray-600" />
              <div>
                <p className="text-lg font-semibold text-gray-300">
                  Upload Disk Images
                </p>
                <p className="text-sm text-gray-500 mt-1">
                  Drag & Drop or Click to Browse
                  <br />
                  <span className="text-xs">(Multiple files allowed)</span>
                </p>
              </div>
              <p className="text-xs text-gray-600 mt-2">
                RAW · DD · E01 · IMG · ISO · BIN · DMG
              </p>
            </div>
          </div>
        </div>

        {/* Uploaded Files List */}
        {files.length > 0 && (
          <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-6 mb-8">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-300">
                Uploaded Files ({files.length})
              </h3>
              <p className="text-sm text-gray-500">
                Total: {(totalSize / 1024 / 1024 / 1024).toFixed(2)} GB
              </p>
            </div>

            <div className="space-y-3">
              {files.map((uploadFile, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between bg-gray-900 border border-gray-800 rounded p-4"
                >
                  <div className="flex items-center gap-3 flex-1">
                    {uploadFile.status === 'completed' ? (
                      <Check className="w-5 h-5 text-green-500 flex-shrink-0" />
                    ) : uploadFile.status === 'error' ? (
                      <X className="w-5 h-5 text-red-500 flex-shrink-0" />
                    ) : (
                      <div className="w-5 h-5 border-2 border-gray-600 border-t-red-500 rounded-full animate-spin flex-shrink-0" />
                    )}

                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-white truncate">
                        {uploadFile.file.name}
                      </p>
                      <div className="flex items-center gap-3 mt-1">
                        <p className="text-xs text-gray-500">
                          {(uploadFile.file.size / 1024 / 1024 / 1024).toFixed(2)} GB
                        </p>
                        {uploadFile.status === 'uploading' && (
                          <div className="flex-1 max-w-xs">
                            <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-red-500 transition-all duration-300"
                                style={{ width: `${uploadFile.progress}%` }}
                              />
                            </div>
                          </div>
                        )}
                        {uploadFile.status === 'completed' && (
                          <span className="text-xs text-green-500">Ready</span>
                        )}
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      removeFile(index);
                    }}
                    className="ml-4 p-1 text-gray-500 hover:text-red-500 transition-colors"
                  >
                    <X className="w-5 h-5" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Start Analysis Button */}
        <div className="flex justify-end">
          <button
            onClick={handleStartAnalysis}
            disabled={!hasCompletedFiles}
            className={`
              px-8 py-3 rounded-lg font-semibold text-lg
              transition-all duration-300
              ${hasCompletedFiles
                ? 'bg-red-600 hover:bg-red-700 text-white shadow-lg hover:shadow-red-500/50 hover:scale-105'
                : 'bg-gray-800 text-gray-600 cursor-not-allowed'
              }
            `}
          >
            START ANALYSIS
          </button>
        </div>
      </div>
    </div>
  );
};

export default CaseEvidenceUpload;
