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

import React, { useState, useEffect } from 'react';
import { Download, Copy, FileText, Binary } from 'lucide-react';

interface DeletedFile {
  inode: number;
  name: string;
  path: string;
  size: number;
  modified: string;
  is_deleted: boolean;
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
}

const DeletedFileViewer: React.FC<{ analysisId?: string }> = ({ analysisId }) => {
  const [deletedFiles, setDeletedFiles] = useState<DeletedFile[]>([]);
  const [selectedFile, setSelectedFile] = useState<DeletedFile | null>(null);
  const [fileContent, setFileContent] = useState<FileContent | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Fetch list of deleted files
  useEffect(() => {
    const fetchDeletedFiles = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch('/api/files/deleted');
        if (!response.ok) throw new Error('Failed to fetch deleted files');
        const data = await response.json();
        setDeletedFiles(data.files || []);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    fetchDeletedFiles();
  }, [analysisId]);

  // Extract file content when file is selected
  useEffect(() => {
    if (!selectedFile) {
      setFileContent(null);
      return;
    }

    const fetchFileContent = async () => {
      setLoading(true);
      setError(null);
      try {
        const response = await fetch(
          `/api/file/content/${selectedFile.inode}?max_bytes=1048576`
        );
        if (!response.ok) throw new Error('Failed to fetch file content');
        const data: FileContent = await response.json();

        if (data.error) {
          setError(data.error);
          setFileContent(null);
        } else {
          setFileContent(data);
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        setFileContent(null);
      } finally {
        setLoading(false);
      }
    };

    fetchFileContent();
  }, [selectedFile]);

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

  return (
    <div className="w-full max-w-6xl mx-auto p-4 space-y-4">
      <h2 className="text-2xl font-bold mb-4">🔍 Deleted File Recovery</h2>

      {error && (
        <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          <p className="font-bold">Error</p>
          <p>{error}</p>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Left Panel: Deleted Files List */}
        <div className="border rounded-lg p-4 bg-gray-50">
          <h3 className="text-lg font-semibold mb-3">
            Deleted Files ({deletedFiles.length})
          </h3>

          {loading && !selectedFile && (
            <div className="text-center py-8">
              <p className="text-gray-500">Loading...</p>
            </div>
          )}

          {deletedFiles.length === 0 && !loading && (
            <div className="text-center py-8">
              <p className="text-gray-500">No deleted files found</p>
            </div>
          )}

          <div className="space-y-2 max-h-96 overflow-y-auto">
            {deletedFiles.map((file) => (
              <button
                key={`${file.inode}-${file.name}`}
                onClick={() => setSelectedFile(file)}
                className={`w-full text-left p-3 rounded border-l-4 transition ${
                  selectedFile?.inode === file.inode
                    ? 'bg-blue-100 border-blue-500'
                    : 'bg-white border-gray-300 hover:bg-gray-100'
                }`}
              >
                <div className="font-semibold truncate text-sm">{file.name}</div>
                <div className="text-xs text-gray-600 mt-1">
                  <div>Inode: {file.inode}</div>
                  <div>Size: {formatFileSize(file.size)}</div>
                  <div>Modified: {file.modified}</div>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Right Panel: File Content */}
        <div className="border rounded-lg p-4 bg-gray-50 flex flex-col">
          {selectedFile ? (
            <>
              <h3 className="text-lg font-semibold mb-3">File Content</h3>

              {loading && (
                <div className="flex-1 flex items-center justify-center">
                  <p className="text-gray-500">Extracting content...</p>
                </div>
              )}

              {fileContent && !loading && (
                <>
                  {/* File Info */}
                  <div className="bg-white p-3 rounded mb-3 text-sm space-y-1">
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
                        <span className="inline-flex items-center gap-1 text-blue-600">
                          <FileText size={16} /> Text
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-orange-600">
                          <Binary size={16} /> Binary
                        </span>
                      )}
                    </div>
                    {fileContent.truncated && (
                      <div className="text-yellow-600">
                        ⚠️ Content truncated (file is larger than {formatFileSize(fileContent.read_bytes)})
                      </div>
                    )}
                  </div>

                  {/* Content Display */}
                  <div className="flex-1 min-h-0 flex flex-col">
                    <div className="text-sm text-gray-600 mb-2">
                      {fileContent.is_text ? 'Text Content' : 'Hex Dump'}
                    </div>
                    <pre className="flex-1 overflow-auto bg-white border rounded p-3 text-xs font-mono whitespace-pre-wrap break-words">
                      {fileContent.content}
                    </pre>
                  </div>

                  {/* Actions */}
                  <div className="flex gap-2 mt-3">
                    <button
                      onClick={handleCopyContent}
                      className="flex items-center gap-2 px-3 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 text-sm"
                    >
                      <Copy size={16} /> Copy
                    </button>
                    <button
                      onClick={handleDownloadContent}
                      className="flex items-center gap-2 px-3 py-2 bg-green-500 text-white rounded hover:bg-green-600 text-sm"
                    >
                      <Download size={16} /> Download
                    </button>
                  </div>
                </>
              )}

              {!loading && !fileContent && (
                <div className="flex-1 flex items-center justify-center">
                  <p className="text-gray-500">Failed to load content</p>
                </div>
              )}
            </>
          ) : (
            <div className="flex-1 flex items-center justify-center">
              <p className="text-gray-500">Select a file to view its content</p>
            </div>
          )}
        </div>
      </div>

      {/* Summary Info */}
      <div className="bg-blue-50 border border-blue-200 rounded p-3 text-sm">
        <p>
          <span className="font-semibold">ℹ️ Info:</span> This tool allows you to recover and
          view content from deleted files. The recovered data depends on whether the filesystem
          sectors have been reused. Larger files are truncated to 1MB by default.
        </p>
      </div>
    </div>
  );
};

export default DeletedFileViewer;
