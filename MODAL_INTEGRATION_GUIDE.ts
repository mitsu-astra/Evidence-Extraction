/**
 * Integration code for Modal Popup with DeletedFileViewer
 * Add this to your forensic-analysis-dashboard.tsx file
 *
 * These are the specific code snippets to integrate
 */

// ============================================================================
// STEP 1: Add these imports at the top of forensic-analysis-dashboard.tsx
// ============================================================================

import Modal from '@/components/ui/Modal';
import DeletedFileViewer from './DeletedFileViewer';
import { useState } from 'react';  // Already imported, just make sure

// ============================================================================
// STEP 2: Add this state variable inside your component function
// ============================================================================

const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);

// ============================================================================
// STEP 3: Add this button to your action buttons section
// ============================================================================

/*
Find where you have your export or download buttons, and add this button nearby:
*/

<button
  onClick={() => setIsDeletedFilesModalOpen(true)}
  className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg flex items-center gap-2 transition-colors"
  title="View recovered deleted files from the disk image"
>
  🔍 Recover Deleted Files
  {selectedAnalysis?.summary?.deletedFiles > 0 && (
    <span className="ml-2 bg-orange-800 px-2 py-1 rounded text-sm font-semibold">
      {selectedAnalysis.summary.deletedFiles}
    </span>
  )}
</button>

// ============================================================================
// STEP 4: Add this Modal component at the end of your render (before closing tags)
// ============================================================================

<Modal
  isOpen={isDeletedFilesModalOpen}
  onClose={() => setIsDeletedFilesModalOpen(false)}
  title="🔍 Recovered Deleted Files"
  size="full"
>
  <DeletedFileViewer analysisId={selectedAnalysis?.id} />
</Modal>

// ============================================================================
// COMPLETE EXAMPLE
// ============================================================================

/*
Here's how the button section might look:

<div className="flex gap-2 flex-wrap">
  <button
    onClick={() => exportReport('pdf')}
    className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded"
  >
    📄 Export PDF
  </button>

  <button
    onClick={() => exportReport('doc')}
    className="px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm rounded"
  >
    📋 Export DOC
  </button>

  {/* NEW BUTTON BELOW */}
  <button
    onClick={() => setIsDeletedFilesModalOpen(true)}
    className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg flex items-center gap-2 transition-colors"
    title="View recovered deleted files from the disk image"
  >
    🔍 Recover Deleted Files
    {selectedAnalysis?.summary?.deletedFiles > 0 && (
      <span className="ml-2 bg-orange-800 px-2 py-1 rounded text-sm font-semibold">
        {selectedAnalysis.summary.deletedFiles}
      </span>
    )}
  </button>
</div>

{/* At the end of your JSX, add: */}
<Modal
  isOpen={isDeletedFilesModalOpen}
  onClose={() => setIsDeletedFilesModalOpen(false)}
  title="🔍 Recovered Deleted Files"
  size="full"
>
  <DeletedFileViewer analysisId={selectedAnalysis?.id} />
</Modal>
*/
