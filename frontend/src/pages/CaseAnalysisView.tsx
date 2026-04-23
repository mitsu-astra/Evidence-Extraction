import React, { useState, useEffect } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, Download, Share2 } from 'lucide-react';
import ForensicAnalysisDashboard from '../components/forensics/forensic-analysis-dashboard';
import ForensicRagChat from '../components/forensics/forensic-rag-chat';
import { AnalysisResultData } from '../App';

/**
 * Case Analysis View - Shows forensic analysis for a specific case
 * Cleaner view without tabs, focused on case data
 */
const CaseAnalysisView: React.FC = () => {
  const { caseId } = useParams<{ caseId: string }>();
  const location = useLocation();
  const navigate = useNavigate();
  
  const [analysisResult, setAnalysisResult] = useState<AnalysisResultData | null>(null);
  const [loading, setLoading] = useState(true);

  // Define case information early
  const caseNumber = location.state?.caseNumber || `CASE-${caseId?.slice(0, 8).toUpperCase()}`;

  // Get case data from navigation state or fetch from backend
  useEffect(() => {
    const fetchAnalysisData = async () => {
      try {
        // 1. Try to get data from navigation state (usually passed from Dashboard)
        if (location.state?.results) {
          const r = location.state.results;
          // If already wrapped in AnalysisResultData shape, use directly
          if (r.status === 'completed' && r.analysisId) {
            setAnalysisResult(r);
          } else {
            // Raw backend data — wrap into AnalysisResultData
            setAnalysisResult({
              analysisId: r.analysis_id || '',
              fileName: r.image_path || 'Evidence File',
              timestamp: r.timestamp || new Date().toISOString(),
              status: 'completed',
              progress: 100,
              results: r,
            });
          }
          setLoading(false);
          return;
        }

        // 2. Try to fetch from backend current status (if analysis just finished)
        try {
            const resStatus = await fetch('http://localhost:5001/api/status');
            if (resStatus.ok) {
              const data = await resStatus.json();
              if (data.status === 'completed' && data.results && (data.current === caseId || !caseId)) {
                setAnalysisResult({
                  analysisId: data.current || caseId || '',
                  fileName: data.results?.image_path?.split(/[\\/]/).pop() || 'Evidence File',
                  timestamp: data.results?.timestamp || new Date().toISOString(),
                  status: 'completed',
                  progress: 100,
                  results: data.results,
                });
                return;
              }
            }
        } catch (e) {
            console.warn('api/status fetch failed or not current case', e);
        }

        // 3. Fallback to Supabase past database record
        if (caseId) {
            const resDetails = await fetch(`http://localhost:5001/api/supabase/cases/${caseId}/details`);
            if (resDetails.ok) {
                const detailsData = await resDetails.json();
                if (detailsData.success && detailsData.results) {
                    setAnalysisResult({
                        analysisId: detailsData.results.analysis_id,
                        fileName: detailsData.results.image_path?.split(/[\\/]/).pop() || 'Evidence File',
                        timestamp: detailsData.results.timestamp || new Date().toISOString(),
                        status: 'completed',
                        progress: 100,
                        results: detailsData.results,
                    });
                }
            }
        }

      } catch (error) {
        console.error('Failed to load analysis data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchAnalysisData();
  }, [caseId, location.state]);

  const handleExport = async (format: 'pdf' | 'docx') => {
    try {
      const response = await fetch(`http://localhost:5001/api/export/${format}`);
      if (!response.ok) throw new Error('Export failed');
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `forensic_analysis_${caseNumber}.${format === 'pdf' ? 'pdf' : 'docx'}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (error) {
      console.error('Export error:', error);
      alert('Export failed. Please try again.');
    }
  };

  const handleShare = async () => {
    const shareUrl = window.location.href;
    const shareText = `Forensic Analysis: ${caseNumber}`;

    // Try using Web Share API if available (mobile devices)
    if (navigator.share) {
      try {
        await navigator.share({
          title: shareText,
          text: `View forensic analysis for ${caseNumber}`,
          url: shareUrl,
        });
      } catch (error) {
        // User cancelled or share failed
        if ((error as Error).name !== 'AbortError') {
          console.error('Share failed:', error);
        }
      }
    } else {
      // Fallback: Copy link to clipboard
      try {
        await navigator.clipboard.writeText(shareUrl);
        alert('Analysis link copied to clipboard!');
      } catch (error) {
        console.error('Copy failed:', error);
        alert('Failed to copy link. Please copy manually: ' + shareUrl);
      }
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-black flex items-center justify-center">
        <div className="flex flex-col items-center gap-3">
          <div className="w-7 h-7 border-2 border-red-800 border-t-transparent rounded-full animate-spin" />
          <p className="text-gray-600 text-[10px] tracking-[0.25em] uppercase">Loading Analysis...</p>
        </div>
      </div>
    );
  }

  return (
    <div 
      className="min-h-screen bg-black text-white"
      style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
    >
      {/* Header */}
      <div className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => navigate('/home')}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </button>

          <div className="flex items-center gap-3">
            <span className="text-sm text-gray-500">{caseNumber}</span>
            <button
              onClick={() => handleExport('pdf')}
              className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded text-sm transition-colors"
            >
              <Download className="w-4 h-4" />
              Export
            </button>
            <button
              onClick={handleShare}
              className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-gray-700 rounded text-sm transition-colors"
            >
              <Share2 className="w-4 h-4" />
              Share
            </button>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Page Title */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2" style={{ fontFamily: 'Oswald, sans-serif' }}>
            FORENSIC ANALYSIS
          </h1>
          <p className="text-gray-400">Detailed analysis results for {caseNumber}</p>
        </div>

        {/* Analysis Dashboard */}
        <section className="mb-12">
          <h2 className="text-2xl font-bold mb-6 border-b border-gray-700 pb-4">
            Analysis Results
          </h2>
          {analysisResult ? (
            <ForensicAnalysisDashboard analysisResult={analysisResult} />
          ) : (
            <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-12 text-center">
              <p className="text-gray-500 mb-4">No analysis results available yet.</p>
              <p className="text-sm text-gray-600">
                Analysis may still be in progress or evidence has not been processed.
              </p>
            </div>
          )}
        </section>

        {/* RAG Chat */}
        <section>
          <h2 className="text-2xl font-bold mb-6 border-b border-gray-700 pb-4">
            🤖 Forensic RAG Assistant
          </h2>
          <ForensicRagChat 
            analysisReady={analysisResult?.status === 'completed'} 
            initialHistory={analysisResult?.results?.chat_history || []}
          />
        </section>
      </div>
    </div>
  );
};

export default CaseAnalysisView;
