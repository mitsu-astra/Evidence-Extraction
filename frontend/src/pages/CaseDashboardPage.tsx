import React, { useEffect, useState } from 'react';
import { useParams, useLocation } from 'react-router-dom';
import CaseDashboard from '../components/forensics/case-dashboard';
import { apiUrl } from '@/lib/api';

const CaseDashboardPage: React.FC = () => {
  const { caseId } = useParams<{ caseId: string }>();
  const location = useLocation();
  const [state, setState] = useState(location.state || {});
  const [loading, setLoading] = useState(!location.state?.results);

  useEffect(() => {
    const fetchCaseDetails = async () => {
      if (!caseId || state.results) return;
      try {
        const response = await fetch(apiUrl(`/api/supabase/cases/${caseId}/details`));
        if (!response.ok) throw new Error('Network response was not ok');
        const data = await response.json();
        if (data.success && data.results) {
          setState((prev: any) => ({
            ...prev,
            results: data.results,
            firFileName: data.firFileName || 'Database Record',
            evidenceCount: data.evidenceCount || 1,
            analysisDate: data.analysisDate,
            caseNumber: prev.caseNumber || `CASE-${caseId.slice(0,8).toUpperCase()}`
          }));
        }
      } catch (error) {
        console.error('Failed to fetch case details:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchCaseDetails();
  }, [caseId, state.results]);

  if (!caseId) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <p className="text-gray-400">Case not found</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <div className="flex flex-col items-center gap-3">
          <div className="w-8 h-8 border-2 border-red-800 border-t-red-500 rounded-full animate-spin" />
          <p className="text-gray-500 tracking-widest text-sm uppercase">Loading Case Data...</p>
        </div>
      </div>
    );
  }

  return (
    <CaseDashboard
      caseId={caseId}
      caseNumber={state?.caseNumber}
      firFileName={state?.firFileName || 'Unknown'}
      evidenceCount={state?.evidenceCount || 0}
      analysisDate={state?.analysisDate || new Date().toISOString()}
      results={state?.results}
      fromHistory={Boolean(state?.fromHistory)}
    />
  );
};

export default CaseDashboardPage;
