import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, BarChart3, FileText, Download, Share2, Calendar, HardDrive, Files } from 'lucide-react';
import { apiUrl } from '@/lib/api';

interface CaseDashboardProps {
  caseId: string;
  caseNumber?: string;
  firFileName: string;
  evidenceCount: number;
  analysisDate: string;
  results?: any;
  fromHistory?: boolean;
}

/**
 * Case Dashboard Component
 * Shows case summary with two main actions: View Analysis and View Report
 */
const CaseDashboard: React.FC<CaseDashboardProps> = ({
  caseId,
  caseNumber,
  firFileName,
  evidenceCount,
  analysisDate,
  results,
  fromHistory = false,
}) => {
  const navigate = useNavigate();

  const fileCount = results?.file_count || 0;
  const totalSize = results?.total_size || 0;
  const totalSizeGB = (totalSize / 1024 / 1024 / 1024).toFixed(2);

  // Prepare state to pass to analysis and report views
  const navigationState = {
    caseId,
    caseNumber,
    firFileName,
    evidenceCount,
    analysisDate,
    results,
  };

  const handleExport = async (format: 'pdf' | 'docx') => {
    try {
      const response = await fetch(apiUrl(`/api/export/${format}`));
      if (!response.ok) throw new Error('Export failed');
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `forensic_report_${caseNumber || caseId}.${format === 'pdf' ? 'pdf' : 'docx'}`;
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
    const shareUrl = `${window.location.origin}/case/${caseId}`;
    const shareText = `Case Dashboard: ${caseNumber || caseId}`;

    // Try using Web Share API if available (mobile devices)
    if (navigator.share) {
      try {
        await navigator.share({
          title: shareText,
          text: `View forensic case dashboard for ${caseNumber || caseId}`,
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
        alert('Case link copied to clipboard!');
      } catch (error) {
        console.error('Copy failed:', error);
        alert('Failed to copy link. Please copy manually: ' + shareUrl);
      }
    }
  };

  return (
    <div 
      className="min-h-screen bg-black text-white"
      style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}
    >
      {/* Header */}
      <div className="border-b border-gray-800 bg-gray-900/50 backdrop-blur-sm">
        <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => navigate(fromHistory ? '/history' : '/home')}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            {fromHistory ? 'Back to View History' : 'Back to Home'}
          </button>
          <div className="flex items-center gap-3">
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
      <div className="max-w-6xl mx-auto px-6 py-12">
        {/* Case Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold mb-2" style={{ fontFamily: 'Oswald, sans-serif' }}>
            {caseNumber || `CASE-${caseId.slice(0, 8).toUpperCase()}`}
          </h1>
          <div className="flex items-center justify-center gap-3 text-sm">
            <span className="flex items-center gap-1 text-green-500">
              <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              Analysis Complete
            </span>
            <span className="text-gray-600">|</span>
            <span className="text-gray-400 flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              {new Date(analysisDate).toLocaleDateString('en-US', { 
                year: 'numeric', 
                month: 'short', 
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
              })}
            </span>
          </div>
        </div>

        {/* Case Summary Card */}
        <div className="bg-gray-900/50 border border-gray-800 rounded-lg p-6 mb-12">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="flex items-start gap-3">
              <FileText className="w-5 h-5 text-red-500 mt-1 flex-shrink-0" />
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                  FIR Document
                </p>
                <p className="text-sm text-white font-medium">{firFileName}</p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <HardDrive className="w-5 h-5 text-red-500 mt-1 flex-shrink-0" />
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                  Evidence Files
                </p>
                <p className="text-sm text-white font-medium">
                  {evidenceCount} disk {evidenceCount === 1 ? 'image' : 'images'}
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <Files className="w-5 h-5 text-red-500 mt-1 flex-shrink-0" />
              <div>
                <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">
                  Files Recovered
                </p>
                <p className="text-sm text-white font-medium">
                  {fileCount.toLocaleString()} files · {totalSizeGB} GB
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Action Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-12">
          {/* View Analysis Card */}
          <div className="group bg-gradient-to-br from-gray-900 to-gray-900/50 border border-gray-800 hover:border-red-500/50 rounded-lg overflow-hidden transition-all duration-300 hover:shadow-lg hover:shadow-red-500/20">
            <div className="p-8">
              <div className="w-12 h-12 bg-red-600/20 rounded-lg flex items-center justify-center mb-4 group-hover:bg-red-600/30 transition-colors">
                <BarChart3 className="w-6 h-6 text-red-500" />
              </div>

              <h3 className="text-2xl font-bold mb-3">VIEW ANALYSIS</h3>
              
              <p className="text-gray-400 text-sm mb-6 leading-relaxed">
                Detailed forensic analysis with:
              </p>

              <ul className="space-y-2 mb-8 text-sm text-gray-500">
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-red-500 rounded-full" />
                  File timeline and metadata
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-red-500 rounded-full" />
                  Hash values and verification
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-red-500 rounded-full" />
                  File type distribution
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-red-500 rounded-full" />
                  AI-powered RAG chat
                </li>
              </ul>

              <button
                onClick={() => navigate(`/case/${caseId}/analysis`, { state: navigationState })}
                className="w-full bg-red-600 hover:bg-red-700 text-white font-semibold py-3 rounded-lg transition-all duration-300 hover:shadow-lg hover:shadow-red-500/50"
              >
                OPEN ANALYSIS
              </button>
            </div>
          </div>

          {/* View Report Card */}
          <div className="group bg-gradient-to-br from-gray-900 to-gray-900/50 border border-gray-800 hover:border-cyan-500/50 rounded-lg overflow-hidden transition-all duration-300 hover:shadow-lg hover:shadow-cyan-500/20">
            <div className="p-8">
              <div className="w-12 h-12 bg-cyan-600/20 rounded-lg flex items-center justify-center mb-4 group-hover:bg-cyan-600/30 transition-colors">
                <FileText className="w-6 h-6 text-cyan-500" />
              </div>

              <h3 className="text-2xl font-bold mb-3">VIEW REPORT</h3>
              
              <p className="text-gray-400 text-sm mb-6 leading-relaxed">
                Formal report with findings:
              </p>

              <ul className="space-y-2 mb-8 text-sm text-gray-500">
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-cyan-500 rounded-full" />
                  Executive summary
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-cyan-500 rounded-full" />
                  Complete file listings
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-cyan-500 rounded-full" />
                  Hash verification table
                </li>
                <li className="flex items-center gap-2">
                  <div className="w-1 h-1 bg-cyan-500 rounded-full" />
                  Export to PDF/DOCX
                </li>
              </ul>

              <button
                onClick={() => navigate(`/case/${caseId}/report`, { state: navigationState })}
                className="w-full bg-cyan-600 hover:bg-cyan-700 text-white font-semibold py-3 rounded-lg transition-all duration-300 hover:shadow-lg hover:shadow-cyan-500/50"
              >
                OPEN REPORT
              </button>
            </div>
          </div>
        </div>

        {/* Recent Cases (Optional - for future) */}
        {/* <div className="bg-gray-900/30 border border-gray-800 rounded-lg p-6">
          <h3 className="text-lg font-semibold mb-4 text-gray-300">
            Recent Cases
          </h3>
          <div className="space-y-2 text-sm text-gray-500">
            <p>• CASE-2026-002 | 2026-03-08 | 4 files</p>
            <p>• CASE-2026-001 | 2026-03-07 | 2 files</p>
          </div>
        </div> */}
      </div>
    </div>
  );
};

export default CaseDashboard;
