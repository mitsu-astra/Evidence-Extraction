import React from 'react';
import { useParams, useLocation } from 'react-router-dom';
import CaseDashboard from '../components/forensics/case-dashboard';

const CaseDashboardPage: React.FC = () => {
  const { caseId } = useParams<{ caseId: string }>();
  const location = useLocation();
  const state = location.state as any;

  if (!caseId) {
    return (
      <div className="min-h-screen bg-black text-white flex items-center justify-center">
        <p className="text-gray-400">Case not found</p>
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
    />
  );
};

export default CaseDashboardPage;
