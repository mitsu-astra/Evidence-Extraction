# HOW TO ADD MODAL POPUP FOR DELETED FILES

## Quick Copy-Paste Solution

### Step 1: Check your current imports in `forensic-analysis-dashboard.tsx`

Make sure you have these imports at the top:

```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import Modal from '@/components/ui/Modal';
import DeletedFileViewer from './DeletedFileViewer';
```

---

### Step 2: Add state variable for modal

Inside your `ForensicAnalysisDashboard` component function, add:

```tsx
export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);

  // ADD THIS NEW LINE:
  const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);

  // ... rest of your code
```

---

### Step 3: Find your action buttons section

Look for where you have your export buttons (PDF, DOC, etc.) and add this button:

```tsx
{/* Existing buttons like Export PDF, Export DOC... then add: */}

<button
  onClick={() => setIsDeletedFilesModalOpen(true)}
  className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg flex items-center gap-2 transition-colors font-semibold"
  title="View recovered deleted files from disk image"
>
  🔍 {selectedAnalysis?.summary?.deletedFiles || 0} Deleted Files
</button>
```

---

### Step 4: Add Modal component before closing return

At the **very end** of your JSX return statement (inside the main `<div>`), add:

```tsx
      {/* ... your existing JSX ... */}

      {/* ADD THIS MODAL SECTION */}
      <Modal
        isOpen={isDeletedFilesModalOpen}
        onClose={() => setIsDeletedFilesModalOpen(false)}
        title="🔍 Recovered Deleted Files"
        size="full"
      >
        <DeletedFileViewer analysisId={selectedAnalysis?.id} />
      </Modal>
    </div>
  );
};
```

---

## What You'll Get

### Before (No Modal):
- ❌ No button visible
- ❌ No way to view deleted files in UI
- ❌ Only accessible via API

### After (With Modal):
- ✅ New orange button showing deleted file count
- ✅ Click button → Beautiful modal popup opens
- ✅ Browse all deleted files inside modal
- ✅ View file content (text or hex)
- ✅ Copy and download functionality
- ✅ Click X to close modal

---

## Visual Preview

```
Dashboard
├─ Analysis Overview
├─ Export PDF button
├─ Export DOC button
└─ 🔍 5 Deleted Files ← NEW BUTTON (orange)
   └─ Click opens modal popup...

Modal Popup (fullscreen overlay)
┌────────────────────────────────────────┐
│ 🔍 Recovered Deleted Files          [X]│
├────────────────────────────────────────┤
│                                         │
│  [File List]    │   [File Content]     │
│  ───────────────┼──────────────────     │
│  • secret.txt ◄─┤  File: secret.txt    │
│  • notes.doc    │  Path: /Users/...    │
│  • data.zip     │  Size: 1.2 KB        │
│                 │  Type: Text          │
│                 │                      │
│                 │  Content:            │
│                 │  These are my        │
│                 │  secret notes...     │
│                 │                      │
│                 │  [COPY] [DOWNLOAD]   │
│                 │                      │
└────────────────────────────────────────┘
```

---

## Complete File Structure

After integration, your imports and state will look like:

```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import type { AnalysisResultData } from '../../App';
import Modal from '@/components/ui/Modal';
import DeletedFileViewer from './DeletedFileViewer';

interface AnalysisResult {
  id: string;
  fileName: string;
  status: 'analyzing' | 'completed' | 'error';
  progress: number;
  message?: string;
  summary?: {
    totalFiles: number;
    recoveredFiles: number;
    deletedFiles: number;  // ← This gets displayed in button
    suspiciousFiles: number;
    encryptedItems: number;
    networkArtifacts: number;
    filesbyType: Record<string, number>;
  };
  error?: string;
  timestamp: string;
}

export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);
  const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false); // ← NEW

  // ... rest of component
```

---

## Testing

1. ✅ Start your app: `npm run dev`
2. ✅ Upload a disk image (DD or E01)
3. ✅ Wait for analysis to complete
4. ✅ Look for new orange button: `🔍 5 Deleted Files`
5. ✅ Click button → Modal opens
6. ✅ Browse deleted files
7. ✅ View content
8. ✅ Click X to close

---

## Troubleshooting

**Button not showing?**
- Make sure state variable is added: `const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);`
- Make sure Modal import is correct: `import Modal from '@/components/ui/Modal';`

**Modal not opening?**
- Check `onClick={() => setIsDeletedFilesModalOpen(true)}` is on the button
- Make sure Modal component is at the end of your JSX

**DeletedFileViewer not showing in modal?**
- Verify import: `import DeletedFileViewer from './DeletedFileViewer';`
- Check `<DeletedFileViewer analysisId={selectedAnalysis?.id} />` is inside Modal

**Styling looks off?**
- All components use Tailwind CSS (same as rest of your app)
- Modal has gray/dark theme to match your app

---

## Need Help?

- Modal component: `frontend/src/components/ui/Modal.tsx`
- DeletedFileViewer: `frontend/src/components/forensics/DeletedFileViewer.tsx`
- Dashboard: `frontend/src/components/forensics/forensic-analysis-dashboard.tsx`
- Integration guide: `MODAL_INTEGRATION_GUIDE.ts` (in project root)

Happy coding! 🚀
