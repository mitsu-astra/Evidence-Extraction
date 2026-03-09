import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../lib/auth-context';
import { FileSearch, LogOut } from 'lucide-react';

/**
 * Authenticated Home Page - Shown after successful login
 * Single "CREATE NEW CASE" button to start the forensic workflow
 */
const AuthenticatedHomePage: React.FC = () => {
  const navigate = useNavigate();
  const { user, signOut } = useAuth();

  const handleLogout = async () => {
    await signOut();
    navigate('/');
  };

  return (
    <div className="min-h-screen bg-black text-white">
      {/* Header */}
      <header className="border-b border-gray-800 bg-gray-900/50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-wide" style={{ fontFamily: 'Oswald, sans-serif' }}>
              FORENSIC CORE
            </h1>
            <p className="text-xs text-gray-500 tracking-widest uppercase">Evidence Analysis Suite v2.1</p>
          </div>
          
          <div className="flex items-center gap-4">
            <div className="text-right">
              <p className="text-sm text-gray-400">{user?.email}</p>
              <p className="text-xs text-gray-600">Investigator</p>
            </div>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 px-4 py-2 bg-gray-800 hover:bg-red-900/50 border border-gray-700 hover:border-red-800 rounded-lg text-sm transition-all"
            >
              <LogOut className="w-4 h-4" />
              Logout
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-16">
        <div className="text-center mb-16">
          <h2 className="text-5xl font-bold mb-4" style={{ fontFamily: 'Oswald, sans-serif' }}>
            DIGITAL FORENSIC ANALYSIS
          </h2>
          <p className="text-gray-400 text-lg">Advanced Investigation & Data Recovery Platform</p>
        </div>

        {/* Main Action Card */}
        <div className="max-w-2xl mx-auto">
          <div className="bg-gradient-to-br from-gray-900 to-black border border-gray-800 rounded-2xl p-12 text-center shadow-2xl">
            <div className="inline-flex items-center justify-center w-24 h-24 rounded-full bg-red-900/20 border-2 border-red-900 mb-6">
              <FileSearch className="w-12 h-12 text-red-500" />
            </div>
            
            <h3 className="text-3xl font-bold mb-4 tracking-wide">Start New Investigation</h3>
            <p className="text-gray-400 mb-8 max-w-md mx-auto">
              Begin a new forensic case by uploading the FIR document and evidence files for analysis
            </p>
            
            <button
              onClick={() => navigate('/create-case')}
              className="group relative px-8 py-4 bg-red-900 hover:bg-red-800 border border-red-700 rounded-lg text-white font-semibold text-lg transition-all shadow-lg hover:shadow-red-900/50 hover:scale-105"
            >
              <span className="relative z-10 flex items-center gap-3 justify-center">
                <FileSearch className="w-5 h-5" />
                CREATE NEW CASE
              </span>
              <div className="absolute inset-0 bg-gradient-to-r from-red-600 to-red-800 opacity-0 group-hover:opacity-100 rounded-lg transition-opacity"></div>
            </button>
          </div>

          {/* Info Cards */}
          <div className="grid grid-cols-3 gap-4 mt-8">
            {[
              { label: 'Supported Formats', value: 'RAW · DD · E01 · IMG · ISO' },
              { label: 'FIR Documents', value: 'PDF · DOCX' },
              { label: 'Export Formats', value: 'PDF · DOCX Reports' },
            ].map((card) => (
              <div
                key={card.label}
                className="bg-black/40 border border-gray-800 rounded-lg p-4 text-center"
              >
                <p className="text-[10px] tracking-[0.2em] uppercase text-gray-500 mb-2">{card.label}</p>
                <p className="text-xs font-bold tracking-wider text-gray-300">{card.value}</p>
              </div>
            ))}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-800 mt-16 bg-gray-900/30">
        <div className="max-w-7xl mx-auto px-6 py-8">
          {/* Footer Content */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-6">
            {/* About Section */}
            <div>
              <h4 className="text-sm font-bold text-gray-300 mb-3 tracking-wider">ABOUT</h4>
              <p className="text-xs text-gray-500 leading-relaxed">
                Forensic Core is a comprehensive digital evidence analysis platform designed for 
                law enforcement and forensic investigators.
              </p>
            </div>

            {/* Quick Links */}
            <div>
              <h4 className="text-sm font-bold text-gray-300 mb-3 tracking-wider">FEATURES</h4>
              <ul className="space-y-2 text-xs text-gray-500">
                <li>• Case Management System</li>
                <li>• Evidence Analysis & Recovery</li>
                <li>• AI-Powered RAG Assistant</li>
                <li>• Comprehensive Reports (PDF/DOCX)</li>
              </ul>
            </div>

            {/* System Info */}
            <div>
              <h4 className="text-sm font-bold text-gray-300 mb-3 tracking-wider">SYSTEM INFO</h4>
              <ul className="space-y-2 text-xs text-gray-500">
                <li>Version: 2.1.0</li>
                <li>Build: 2026.03.09</li>
                <li>Status: Operational</li>
                <li>Security: Chain of Custody Verified</li>
              </ul>
            </div>
          </div>

          {/* Copyright */}
          <div className="border-t border-gray-800 pt-6 text-center">
            <p className="text-xs text-gray-600 tracking-widest uppercase mb-2">
              Forensic Core v2.1 · Secure Evidence Processing
            </p>
            <p className="text-xs text-gray-700">
              © 2026 Digital Forensic Analysis Suite. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default AuthenticatedHomePage;
