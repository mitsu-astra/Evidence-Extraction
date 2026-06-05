/**
 * DeletedFileViewer.tsx - Component to view deleted files
 *
 * This component allows users to:
 * 1. View list of deleted files from forensic analysis
 * 2. Click on a file to view its recovered content
 * 3. Download or export the content
 *
 * Usage:
 * <DeletedFileViewer analysisId="20260424_153000" />
 */

import React, { useState, useEffect, useRef } from 'react';
import { Download, Copy, FileText, Binary } from 'lucide-react';
import { apiUrl } from '@/lib/api';

const DEFAULT_PREVIEW_BYTES = 2 * 1024 * 1024; // 2MB
const LARGE_PREVIEW_BYTES = 10 * 1024 * 1024; // 10MB
const MAX_RENDER_CHARS = 200000; // Keep DOM render responsive

interface DeletedFile {
  inode: number;
  name: string;
  path: string;
  size: number;
  modified: string;
  is_deleted: boolean;
  recoverable?: boolean;
}

interface FileContent {
  content: string;
  size: number;
  read_bytes: number;
  inode: number;
  file_name: string;
  file_path: string;
  is_deleted: boolean;
  is_text: boolean;
  preview: boolean;
  truncated: boolean;
  error: string | null;
  recovered_via?: string;
}

const DeletedFileViewer: React.FC<{ analysisId?: string }> = ({ analysisId }) => {
  const [deletedFiles, setDeletedFiles] = useState<DeletedFile[]>([]);
  const [selectedFile, setSelectedFile] = useState<DeletedFile | null>(null);
  const [fileContent, setFileContent] = useState<FileContent | null>(null);
  const [loadingList, setLoadingList] = useState(false);
  const [loadingContent, setLoadingContent] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const requestSeqRef = useRef(0);
  const activeAbortRef = useRef<AbortController | null>(null);

  // Fetch list of deleted files
  useEffect(() => {
    const fetchDeletedFiles = async () => {
      setLoadingList(true);
      setError(null);
      try {
        // Use explicit port 5001 for backend API
        const query = analysisId ? `?analysis_id=${encodeURIComponent(analysisId)}` : '';
        const response = await fetch(apiUrl(`/api/files/deleted${query}`));
        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          throw new Error(errorData.error || `HTTP ${response.status}`);
        }
        const data = await response.json();
        console.log('[DeletedFileViewer] Fetched deleted files:', data);
        setDeletedFiles(data.files || []);
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Unknown error';
        console.error('[DeletedFileViewer] Error fetching deleted files:', errorMsg);
        setError(errorMsg);
        setDeletedFiles([]);
      } finally {
        setLoadingList(false);
      }
    };

    fetchDeletedFiles();
  }, [analysisId]);

  // Extract file content when file is selected
  const fetchFileContent = async (file: DeletedFile, maxBytes: number) => {
    const requestSeq = ++requestSeqRef.current;
    if (activeAbortRef.current) {
      activeAbortRef.current.abort();
    }
    const controller = new AbortController();
    activeAbortRef.current = controller;
    const timeoutId = window.setTimeout(() => controller.abort(), 45000);

    setLoadingContent(true);
    setError(null);
    try {
      const query = new URLSearchParams({
        max_bytes: String(maxBytes),
        file_name: file.name || '',
        file_path: file.path || '',
        file_size: String(file.size || 0),
      });
      if (analysisId) {
        query.set('analysis_id', analysisId);
      }
      const response = await fetch(apiUrl(`/api/file/content/${file.inode}?${query.toString()}`), {
        signal: controller.signal,
      });
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP ${response.status}`);
      }
      const data: FileContent = await response.json();

      if (requestSeq !== requestSeqRef.current) return;

      if (data.error) {
        setError(data.error);
        setFileContent(null);
      } else {
        setFileContent(data);
      }
    } catch (err) {
      if (requestSeq !== requestSeqRef.current) return;
      if (err instanceof DOMException && err.name === 'AbortError') {
        setError('Recovery request timed out. Try a smaller preview or click the file again.');
      } else {
        setError(err instanceof Error ? err.message : 'Unknown error');
      }
      setFileContent(null);
    } finally {
      window.clearTimeout(timeoutId);
      if (requestSeq !== requestSeqRef.current) return;
      setLoadingContent(false);
    }
  };

  useEffect(() => {
    if (!selectedFile) {
      setFileContent(null);
      return;
    }

    fetchFileContent(selectedFile, DEFAULT_PREVIEW_BYTES);
  }, [selectedFile]);

  useEffect(() => {
    return () => {
      if (activeAbortRef.current) {
        activeAbortRef.current.abort();
      }
    };
  }, []);

  const formatFileSize = (bytes: number): string => {
    if (bytes >= 1073741824) return `${(bytes / 1073741824).toFixed(2)} GB`;
    if (bytes >= 1048576) return `${(bytes / 1048576).toFixed(2)} MB`;
    if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${bytes} B`;
  };

  const handleCopyContent = () => {
    if (fileContent?.content) {
      navigator.clipboard.writeText(fileContent.content);
      alert('Content copied to clipboard');
    }
  };

  const handleDownloadContent = () => {
    if (!fileContent?.content || !selectedFile) return;

    const element = document.createElement('a');
    const file = new Blob([fileContent.content], {
      type: fileContent.is_text ? 'text/plain' : 'text/plain'
    });
    element.href = URL.createObjectURL(file);
    element.download = `${selectedFile.name}.recovered`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  const displayedContent = fileContent?.content
    ? fileContent.content.slice(0, MAX_RENDER_CHARS)
    : '';
  const uiTruncated = Boolean(fileContent?.content && fileContent.content.length > MAX_RENDER_CHARS);

  return (
    <div className="w-full max-w-6xl mx-auto p-4 space-y-4">
      <h2 className="text-2xl font-bold mb-4 text-white">🔍 Deleted File Recovery</h2>

      {error && (
        <div className="bg-red-900 border border-red-700 text-red-200 px-4 py-3 rounded">
          <p className="font-bold">Error</p>
          <p>{error}</p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Left Panel: Deleted Files List */}
        <div className="border border-gray-700 rounded-lg p-4 bg-gray-800">
          <h3 className="text-lg font-semibold mb-3 text-gray-100">
            Deleted Files ({deletedFiles.length})
          </h3>

          {loadingList && !selectedFile && (
            <div className="text-center py-8">
              <p className="text-gray-400">Loading...</p>
            </div>
          )}

          {deletedFiles.length === 0 && !loadingList && (
            <div className="text-center py-8">
              <p className="text-gray-400">No deleted files found</p>
            </div>
          )}

          <div className="space-y-2 max-h-96 overflow-y-auto">
            {deletedFiles.map((file) => (
              <button
                key={`${file.inode}-${file.name}`}
                onClick={() => {
                  setSelectedFile(file);
                }}
                className={`w-full text-left p-3 rounded border-l-4 transition ${
                  selectedFile?.inode === file.inode
                    ? 'bg-orange-900 border-orange-500 text-orange-100'
                    : 'bg-gray-700 border-gray-600 text-gray-300 hover:bg-gray-600'
                }`}
              >
                <div className="font-semibold truncate text-sm">{file.name}</div>
                <div className="text-xs mt-1 opacity-80">
                  <div>Inode: {file.inode}</div>
                  <div>Size: {formatFileSize(file.size)}</div>
                  <div>Modified: {file.modified}</div>
                  {(file.inode <= 0 || file.recoverable === false) && (
                    <div className="text-yellow-300 mt-1">No inode metadata, using carving fallback</div>
                  )}
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Right Panel: File Content */}
        <div className="border border-gray-700 rounded-lg p-4 bg-gray-800 flex flex-col">
          {selectedFile ? (
            <>
              <h3 className="text-lg font-semibold mb-3 text-gray-100">File Content</h3>

              {loadingContent && (
                <div className="flex-1 flex items-center justify-center">
                  <p className="text-gray-400">Extracting content...</p>
                </div>
              )}

              {fileContent && !loadingContent && (
                <>
                  {/* File Info */}
                  <div className="bg-gray-700 p-3 rounded mb-3 text-sm space-y-1 text-gray-100">
                    <div>
                      <span className="font-semibold">File:</span> {fileContent.file_name}
                    </div>
                    <div>
                      <span className="font-semibold">Path:</span> {fileContent.file_path}
                    </div>
                    <div>
                      <span className="font-semibold">Size:</span>{' '}
                      {formatFileSize(fileContent.size)} (Read:{' '}
                      {formatFileSize(fileContent.read_bytes)})
                    </div>
                    <div>
                      <span className="font-semibold">Type:</span>{' '}
                      {fileContent.is_text ? (
                        <span className="inline-flex items-center gap-1 text-blue-400">
                          <FileText size={16} /> Text
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-orange-400">
                          <Binary size={16} /> Binary
                        </span>
                      )}
                    </div>
                    <div>
                      <span className="font-semibold">Recovered Via:</span>{' '}
                      <span className="text-cyan-300">{fileContent.recovered_via || 'inode'}</span>
                    </div>
                    {fileContent.truncated && (
                      <div className="text-yellow-400">
                        ⚠️ Content truncated (file is larger than {formatFileSize(fileContent.read_bytes)})
                      </div>
                    )}
                    {uiTruncated && (
                      <div className="text-yellow-300">
                        ⚠️ UI preview limited to {formatFileSize(MAX_RENDER_CHARS)} to keep the page responsive.
                      </div>
                    )}
                  </div>

                  {/* Content Display */}
                  <div className="flex-1 min-h-0 flex flex-col">
                    <div className="text-sm text-gray-400 mb-2">
                      {fileContent.is_text ? 'Text Content' : 'Hex Dump'}
                    </div>
                    <pre className="flex-1 overflow-auto bg-gray-900 border border-gray-700 rounded p-3 text-xs font-mono whitespace-pre text-gray-300">
                      {displayedContent}
                    </pre>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-2 mt-3">
                    <button
                      onClick={() => selectedFile && fetchFileContent(selectedFile, LARGE_PREVIEW_BYTES)}
                      disabled={loadingContent}
                      className="flex items-center gap-2 px-3 py-2 bg-gray-600 text-white rounded hover:bg-gray-700 text-sm disabled:opacity-60"
                    >
                      Load Larger Preview (10MB)
                    </button>
                    <button
                      onClick={handleCopyContent}
                      className="flex items-center gap-2 px-3 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 text-sm"
                    >
                      <Copy size={16} /> Copy
                    </button>
                    <button
                      onClick={handleDownloadContent}
                      className="flex items-center gap-2 px-3 py-2 bg-green-600 text-white rounded hover:bg-green-700 text-sm"
                    >
                      <Download size={16} /> Download
                    </button>
                  </div>
                </>
              )}

              {!loadingContent && !fileContent && (
                <div className="flex-1 flex items-center justify-center">
                  <p className="text-gray-400">Failed to load content</p>
                </div>
              )}
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center">
              <p className="text-gray-400">Select a file to view its content</p>
            </div>
          )}
        </div>
      </div>

      {/* Summary Info */}
      <div className="bg-blue-900 border border-blue-700 rounded p-3 text-sm text-blue-100">
        <p>
          <span className="font-semibold">ℹ️ Info:</span> This tool allows you to recover and
          view content from deleted files. The recovered data depends on whether the filesystem
          sectors have been reused. Initial preview is 2MB; use "Load Larger Preview" for up to 10MB.
        </p>
      </div>
    </div>
  );
};

export default DeletedFileViewer;
