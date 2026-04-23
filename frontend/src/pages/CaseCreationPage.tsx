import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import CaseFirUpload, { FirData } from '../components/forensics/case-fir-upload';
import CaseEvidenceUpload from '../components/forensics/case-evidence-upload';

type CaseCreationStep = 'fir' | 'evidence' | 'analyzing';

const CaseCreationPage: React.FC = () => {
  const navigate = useNavigate();
  const [step, setStep] = useState<CaseCreationStep>('fir');
  const [firData, setFirData] = useState<FirData | null>(null);
  const [evidenceFiles, setEvidenceFiles] = useState<File[]>([]);
  // const [isAnalyzing, setIsAnalyzing] = useState(false); // Removed - not needed
  const [progress, setProgress] = useState(0);

  const handleFirComplete = (data: FirData) => {
    setFirData(data);
    setStep('evidence');
  };

  const handleEvidenceComplete = async (files: File[]) => {
    setEvidenceFiles(files);
    setStep('analyzing');

    try {
      // Upload the first evidence file
      const firstFile = files[0];
      if (!firstFile) {
        throw new Error('No evidence files provided');
      }

      // Step 1: Create Case in DB
      const uid = localStorage.getItem('kmit_uid');
      if (!uid) throw new Error('User UID missing - please relogin');

      const createCaseResponse = await fetch('http://localhost:5001/api/supabase/cases', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          case_number: firData?.caseNumber || `CASE-${Date.now().toString().slice(-6)}`,
          case_name: `Analysis of ${firstFile.name}`,
          uid: uid
        }),
      });
      
      let dbCaseId = '';
      if (createCaseResponse.ok) {
        const createCaseData = await createCaseResponse.json();
        if (createCaseData.success && createCaseData.case) {
          dbCaseId = createCaseData.case.case_id;
        }
      }

      // Step 2: Upload file
      setProgress(10);
      const uploadFormData = new FormData();
      uploadFormData.append('file', firstFile);
      
      const uploadResponse = await fetch('http://localhost:5001/api/upload', {
        method: 'POST',
        body: uploadFormData,
      });

      if (!uploadResponse.ok) {
        throw new Error('File upload failed');
      }

      const uploadData = await uploadResponse.json();
      setProgress(30);

      // Step 3: Start analysis
      const analyzeResponse = await fetch('http://localhost:5001/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          image_path: uploadData.filepath,
          case_id: dbCaseId,
          uid: uid
        }),
      });

      if (!analyzeResponse.ok) {
        throw new Error('Analysis failed to start');
      }

      const analyzeData = await analyzeResponse.json();
      const analysisId = analyzeData.analysis_id;

      // Step 3: Poll for progress
      const pollInterval = setInterval(async () => {
        try {
          const statusResponse = await fetch('http://localhost:5001/api/status');
          if (statusResponse.ok) {
            const statusData = await statusResponse.json();
            
            setProgress(statusData.progress || 0);

            if (statusData.status === 'completed') {
              clearInterval(pollInterval);
              setProgress(100);
              
              // Navigate to case analysis view with results
              setTimeout(() => {
                const caseId = dbCaseId || analysisId || `case-${Date.now()}`;
                const analysisResultData = {
                  analysisId: analysisId,
                  fileName: firstFile.name,
                  timestamp: statusData.results?.timestamp || new Date().toISOString(),
                  status: 'completed' as const,
                  progress: 100,
                  results: statusData.results,
                };
                
                navigate(`/case/${caseId}/analysis`, {
                  state: {
                    caseId,
                    caseNumber: firData?.caseNumber || `CASE-${caseId.slice(0, 8).toUpperCase()}`,
                    firFileName: firData?.file.name,
                    evidenceCount: files.length,
                    analysisDate: new Date().toISOString(),
                    results: analysisResultData,
                  }
                });
              }, 500);
            } else if (statusData.status === 'error') {
              clearInterval(pollInterval);
              throw new Error(statusData.message || 'Analysis failed');
            }
          }
        } catch (pollError) {
          console.error('Polling error:', pollError);
        }
      }, 1000); // Poll every second

    } catch (error) {
      console.error('Analysis failed:', error);
      alert(`Analysis failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setStep('evidence'); // Go back to evidence upload
    }
  };

  if (step === 'analyzing') {
    return (
      <div 
        className="min-h-screen bg-black text-white flex items-center justify-center"
        style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
      >
        <div className="max-w-2xl w-full px-6">
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold mb-4" style={{ fontFamily: 'Oswald, sans-serif' }}>
              ANALYZING EVIDENCE
            </h1>
            <p className="text-gray-400">Please wait while we process your evidence files</p>
          </div>

          {/* Case Info */}
          <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-6 mb-8">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-gray-500 mb-1">Case</p>
                <p className="text-white">{firData?.caseNumber || 'Auto-generated'}</p>
              </div>
              <div>
                <p className="text-gray-500 mb-1">FIR Document</p>
                <p className="text-white">{firData?.file.name}</p>
              </div>
              <div className="col-span-2">
                <p className="text-gray-500 mb-1">Evidence Files</p>
                <p className="text-white">
                  Processing {evidenceFiles.length} disk {evidenceFiles.length === 1 ? 'image' : 'images'}
                </p>
              </div>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-8">
            <div className="mb-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-gray-400">Analysis Progress</span>
                <span className="text-sm font-semibold text-white">{progress}%</span>
              </div>
              <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-red-600 to-red-500 transition-all duration-300"
                  style={{ width: `${progress}%` }}
                />
              </div>
            </div>

            {/* Status Messages */}
            <div className="space-y-3 text-sm">
              <div className="flex items-center gap-3">
                {progress < 20 ? (
                  <div className="w-4 h-4 border-2 border-red-500 border-t-transparent rounded-full animate-spin" />
                ) : (
                  <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                )}
                <span className={progress >= 20 ? 'text-green-500' : 'text-gray-400'}>
                  Scanning files...
                </span>
              </div>

              <div className="flex items-center gap-3">
                {progress < 40 ? (
                  <div className="w-4 h-4 border-2 border-gray-600 rounded-full" />
                ) : progress < 60 ? (
                  <div className="w-4 h-4 border-2 border-red-500 border-t-transparent rounded-full animate-spin" />
                ) : (
                  <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                )}
                <span className={progress >= 60 ? 'text-green-500' : progress >= 40 ? 'text-gray-400' : 'text-gray-600'}>
                  Computing hashes...
                </span>
              </div>

              <div className="flex items-center gap-3">
                {progress < 60 ? (
                  <div className="w-4 h-4 border-2 border-gray-600 rounded-full" />
                ) : progress < 80 ? (
                  <div className="w-4 h-4 border-2 border-red-500 border-t-transparent rounded-full animate-spin" />
                ) : (
                  <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                )}
                <span className={progress >= 80 ? 'text-green-500' : progress >= 60 ? 'text-gray-400' : 'text-gray-600'}>
                  Timeline generation...
                </span>
              </div>

              <div className="flex items-center gap-3">
                {progress < 80 ? (
                  <div className="w-4 h-4 border-2 border-gray-600 rounded-full" />
                ) : progress < 100 ? (
                  <div className="w-4 h-4 border-2 border-red-500 border-t-transparent rounded-full animate-spin" />
                ) : (
                  <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                    <svg className="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                )}
                <span className={progress >= 100 ? 'text-green-500' : progress >= 80 ? 'text-gray-400' : 'text-gray-600'}>
                  Generating report...
                </span>
              </div>
            </div>
          </div>

          <p className="text-center text-gray-500 text-sm mt-6">
            [ DO NOT CLOSE THIS WINDOW ]
          </p>
        </div>
      </div>
    );
  }

  if (step === 'evidence' && firData) {
    return (
      <CaseEvidenceUpload
        firData={firData}
        onBack={() => setStep('fir')}
        onComplete={handleEvidenceComplete}
      />
    );
  }

  return <CaseFirUpload onComplete={handleFirComplete} />;
};

export default CaseCreationPage;
