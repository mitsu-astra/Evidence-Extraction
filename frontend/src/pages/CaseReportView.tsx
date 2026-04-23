import React, { useState, useEffect } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import { ArrowLeft, Download, Share2, Calendar, FileText, HardDrive } from 'lucide-react';
import ForensicAnalysisDashboard from '../components/forensics/forensic-analysis-dashboard';
import { AnalysisResultData } from '../App';

/**
 * Case Report View - Shows formal forensic report for a specific case
 * Includes analysis summary and export options
 */
const CaseReportView: React.FC = () => {
  const { caseId } = useParams<{ caseId: string }>();
  const location = useLocation();
  const navigate = useNavigate();
  
  const [analysisResult, setAnalysisResult] = useState<AnalysisResultData | null>(null);
  const [loading, setLoading] = useState(true);
  const [isDownloading, setIsDownloading] = useState(false);

  // Define case information early
  const caseNumber = location.state?.caseNumber || `CASE-${caseId?.slice(0, 8).toUpperCase()}`;
  const firFileName = location.state?.firFileName || 'FIR Document';
  const evidenceCount = location.state?.evidenceCount || 0;
  const analysisDate = location.state?.analysisDate || new Date().toISOString();

  // Get case data from navigation state or fetch from backend
  useEffect(() => {
    const fetchAnalysisData = async () => {
      try {
        // First, try to get data from navigation state
        if (location.state?.results) {
          const r = location.state.results;
          if (r.status === 'completed' && r.analysisId) {
            setAnalysisResult(r);
          } else {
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

        // Try active analysis status
        try {
          const res = await fetch('http://localhost:5001/api/status');
          if (res.ok) {
            const data = await res.json();
            if (data.status === 'completed' && data.results) {
              setAnalysisResult({
                analysisId: data.current || caseId || '',
                fileName: data.results?.image_path?.split(/[\\/]/).pop() || 'Evidence File',
                timestamp: data.results?.timestamp || new Date().toISOString(),
                status: 'completed',
                progress: 100,
                results: data.results,
              });
              setLoading(false);
              return;
            }
          }
        } catch (e) {
          console.warn('api/status not available', e);
        }

        // Fallback to Supabase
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

  const handleDownload = async (format: 'pdf' | 'docx') => {
    setIsDownloading(true);
    try {
      const response = await fetch(`http://localhost:5001/api/export/${format}`);
      if (!response.ok) throw new Error('Download failed');
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `forensic_report_${caseNumber}.${format === 'pdf' ? 'pdf' : 'docx'}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (e) {
      alert(e instanceof Error ? e.message : 'Download failed');
    } finally {
      setIsDownloading(false);
    }
  };

  const handleShare = async () => {
    const shareUrl = window.location.href;
    const shareText = `Forensic Report: ${caseNumber}`;

    // Try using Web Share API if available (mobile devices)
    if (navigator.share) {
      try {
        await navigator.share({
          title: shareText,
          text: `View forensic analysis report for ${caseNumber}`,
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
        alert('Report link copied to clipboard!');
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
          <p className="text-gray-600 text-[10px] tracking-[0.25em] uppercase">Loading Report...</p>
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
            FORENSIC REPORT
          </h1>
          <p className="text-gray-400">Official forensic investigation report for {caseNumber}</p>
        </div>

        {analysisResult ? (
          <>
            {/* Report Summary Card */}
            <section className="bg-black/40 border border-gray-700 rounded-xl p-8 mb-8">
              <h3 className="text-xl font-bold text-gray-200 mb-6 tracking-wider uppercase flex items-center gap-2">
                <FileText className="w-5 h-5 text-red-500" />
                Report Summary
              </h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 text-sm">
                <div className="flex items-start gap-3">
                  <Calendar className="w-5 h-5 text-gray-500 mt-0.5" />
                  <div>
                    <p className="text-gray-500 mb-1">Analysis Date</p>
                    <p className="text-gray-200 font-semibold">
                      {new Date(analysisDate).toLocaleDateString('en-US', { 
                        year: 'numeric', 
                        month: 'long', 
                        day: 'numeric',
                        hour: '2-digit',
                        minute: '2-digit'
                      })}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <FileText className="w-5 h-5 text-gray-500 mt-0.5" />
                  <div>
                    <p className="text-gray-500 mb-1">FIR Document</p>
                    <p className="text-gray-200 font-semibold">{firFileName}</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <HardDrive className="w-5 h-5 text-gray-500 mt-0.5" />
                  <div>
                    <p className="text-gray-500 mb-1">Evidence Files</p>
                    <p className="text-gray-200 font-semibold">
                      {evidenceCount} disk {evidenceCount === 1 ? 'image' : 'images'} analyzed
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="w-5 h-5 text-gray-500 mt-0.5 font-mono font-bold">#</div>
                  <div>
                    <p className="text-gray-500 mb-1">Case Number</p>
                    <p className="text-gray-200 font-semibold font-mono">{caseNumber}</p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="w-5 h-5 text-gray-500 mt-0.5 font-mono font-bold">ID</div>
                  <div>
                    <p className="text-gray-500 mb-1">Analysis ID</p>
                    <p className="text-gray-200 font-semibold font-mono text-xs">
                      {analysisResult.analysisId}
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="w-5 h-5 flex items-center justify-center mt-0.5">
                    <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
                  </div>
                  <div>
                    <p className="text-gray-500 mb-1">Status</p>
                    <p className="text-green-400 font-bold uppercase">Completed</p>
                  </div>
                </div>
              </div>
            </section>

            {/* Analysis Dashboard */}
            <section className="mb-8">
              <h2 className="text-2xl font-bold mb-6 border-b border-gray-700 pb-4">
                Detailed Findings
              </h2>
              <ForensicAnalysisDashboard analysisResult={analysisResult} />
            </section>

            {/* Download Options */}
            <section className="bg-gradient-to-br from-gray-900 to-black border border-gray-800 rounded-xl p-8">
              <h3 className="text-xl font-bold mb-6 flex items-center gap-2">
                <Download className="w-5 h-5 text-red-500" />
                Export Report
              </h3>
              
              <p className="text-gray-400 mb-6">
                Download the complete forensic analysis report in your preferred format
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <button
                  onClick={() => handleDownload('pdf')}
                  disabled={isDownloading}
                  className="group flex items-center justify-between px-6 py-4 rounded-lg bg-red-900/40 hover:bg-red-900/60 border border-red-800/50 hover:border-red-700 text-white font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-red-500/20 rounded-lg flex items-center justify-center group-hover:bg-red-500/30 transition-colors">
                      <FileText className="w-5 h-5 text-red-400" />
                    </div>
                    <div className="text-left">
                      <p className="font-semibold">PDF Report</p>
                      <p className="text-xs text-gray-400">Professional document format</p>
                    </div>
                  </div>
                  <Download className="w-5 h-5 text-red-400 group-hover:translate-y-1 transition-transform" />
                </button>

                <button
                  onClick={() => handleDownload('docx')}
                  disabled={isDownloading}
                  className="group flex items-center justify-between px-6 py-4 rounded-lg bg-cyan-900/40 hover:bg-cyan-900/60 border border-cyan-800/50 hover:border-cyan-700 text-white font-semibold transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 bg-cyan-500/20 rounded-lg flex items-center justify-center group-hover:bg-cyan-500/30 transition-colors">
                      <FileText className="w-5 h-5 text-cyan-400" />
                    </div>
                    <div className="text-left">
                      <p className="font-semibold">DOCX Report</p>
                      <p className="text-xs text-gray-400">Editable document format</p>
                    </div>
                  </div>
                  <Download className="w-5 h-5 text-cyan-400 group-hover:translate-y-1 transition-transform" />
                </button>
              </div>

              {isDownloading && (
                <div className="mt-4 flex items-center justify-center gap-2 text-sm text-gray-500">
                  <div className="w-4 h-4 border-2 border-gray-600 border-t-transparent rounded-full animate-spin" />
                  Preparing download...
                </div>
              )}
            </section>
          </>
        ) : (
          <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-12 text-center">
            <p className="text-gray-500 mb-4">No report available yet.</p>
            <p className="text-sm text-gray-600">
              Analysis may still be in progress or evidence has not been processed.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default CaseReportView;
