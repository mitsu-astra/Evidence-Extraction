import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/auth-context';
import { Clock, FolderOpen, ArrowLeft, Search } from 'lucide-react';
import { apiUrl } from '@/lib/api';

interface CaseHistory {
  id: number;
  case_id: string;
  case_number: string;
  case_name: string;
  created_at: string;
  status: string;
}

const CaseHistoryPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [cases, setCases] = useState<CaseHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    const fetchHistory = async () => {
      const uid = user?.uid || localStorage.getItem('kmit_uid');
      if (!uid) {
        setLoading(false);
        return;
      }
      try {
        const response = await fetch(apiUrl(`/api/supabase/cases/${uid}`));
        if (!response.ok) throw new Error('Failed to fetch case history');
        const data = await response.json();
        if (data.success) {
          setCases(data.cases || []);
        } else {
          setError(data.error);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, [user]);

  const filteredCases = cases.filter(
    (c) =>
      c.case_number?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      c.case_name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="min-h-screen bg-black text-white" style={{ fontFamily: "'Oswald', 'Righteous', sans-serif", letterSpacing: '0.02em' }}>
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <button
            onClick={() => navigate('/home')}
            className="flex items-center gap-2 text-gray-400 hover:text-white transition-colors uppercase tracking-widest text-sm"
          >
            <ArrowLeft className="w-4 h-4" />
            Back to Home
          </button>
          
          <div className="text-right">
            <h1 className="text-xl font-bold tracking-wide text-red-500">CASE HISTORY</h1>
            <p className="text-xs text-gray-500 tracking-widest uppercase">{localStorage.getItem('investigator_name') || user?.email?.split('@')[0] || 'Investigator'}</p>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-5xl mx-auto px-6 py-12">
        <div className="flex flex-col md:flex-row justify-between items-center mb-10 gap-4">
          <div>
            <h2 className="text-4xl font-bold mb-2">Investigation Archive</h2>
            <p className="text-gray-400">View and resume past forensic analysis cases</p>
          </div>
          
          <div className="relative w-full md:w-72">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
            <input
              type="text"
              placeholder="Search Case Number..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full bg-gray-900 border border-gray-700 focus:border-red-500 rounded-lg py-2 pl-10 pr-4 text-sm text-white placeholder-gray-500 outline-none transition-all"
            />
          </div>
        </div>

        {loading ? (
          <div className="text-center py-20 flex flex-col items-center justify-center">
            <div className="w-10 h-10 border-4 border-red-900 border-t-red-500 rounded-full animate-spin mb-4" />
            <p className="text-gray-500 tracking-widest uppercase text-sm">Loading Archives...</p>
          </div>
        ) : error ? (
          <div className="bg-red-900/20 border border-red-900 text-red-400 p-6 rounded-lg text-center">
            <p>{error}</p>
          </div>
        ) : filteredCases.length === 0 ? (
          <div className="text-center py-20 bg-gray-900/30 border border-gray-800 rounded-xl">
            <FolderOpen className="w-16 h-16 text-gray-600 mx-auto mb-4 opacity-50" />
            <p className="text-xl text-gray-400 mb-2">No cases found</p>
            <p className="text-sm text-gray-600">Start a new investigation to build your archive.</p>
          </div>
        ) : (
          <div className="grid gap-4">
            {filteredCases.map((c) => (
              <div
                key={c.id}
                className="group flex items-center justify-between bg-gray-900/40 border border-gray-700 hover:border-red-900/70 p-6 rounded-xl transition-all hover:bg-gray-800/60"
              >
                <div className="flex items-center gap-6">
                  <div className="w-12 h-12 rounded-full bg-black border border-gray-700 flex items-center justify-center group-hover:border-red-500 transition-colors">
                    <FolderOpen className="w-5 h-5 text-gray-400 group-hover:text-red-400" />
                  </div>
                  <div>
                    <h3 className="text-xl font-bold tracking-wide text-white mb-1 group-hover:text-red-50">
                      {c.case_number}
                    </h3>
                    <p className="text-gray-400 text-sm">
                      {c.case_name || 'No Description Available'}
                    </p>
                  </div>
                </div>
                
                <div className="flex items-center gap-8">
                  <div className="text-right hidden sm:block">
                    <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Created</p>
                    <div className="flex items-center justify-end gap-2 text-sm text-gray-300">
                      <Clock className="w-4 h-4 text-gray-500" />
                      {new Date(c.created_at).toLocaleDateString()}
                    </div>
                  </div>
                  <button
                    onClick={() => navigate(`/case/${c.case_id}/dashboard`, { 
                      state: { caseNumber: c.case_number, analysisDate: c.created_at, fromHistory: true } 
                    })}
                    className="px-6 py-2 bg-black border border-red-900/50 hover:border-red-500 hover:bg-red-900/20 text-white rounded-lg text-sm transition-all whitespace-nowrap"
                  >
                    View Details
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
};

export default CaseHistoryPage;
