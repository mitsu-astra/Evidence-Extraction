# How to View Deleted Files in Your App

You have **4 ways** to add the deleted file viewer:

---

## 🟢 Method 1: Add Tab to Dashboard (EASIEST - 2 minutes)

Add a tab button to your forensic analysis dashboard:

```tsx
// In your forensic-analysis-dashboard.tsx
import DeletedFileViewer from './DeletedFileViewer';
import { useState } from 'react';

export const ForensicAnalysisDashboard = ({ analysisResult }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'deleted-files'>('overview');

  return (
    <div className="w-full space-y-6">
      {/* Tab Buttons */}
      <div className="flex gap-2 border-b">
        <button
          onClick={() => setActiveTab('overview')}
          className={`px-4 py-2 font-semibold ${
            activeTab === 'overview'
              ? 'border-b-2 border-blue-500 text-blue-500'
              : 'text-gray-600'
          }`}
        >
          📊 Analysis Overview
        </button>
        <button
          onClick={() => setActiveTab('deleted-files')}
          className={`px-4 py-2 font-semibold ${
            activeTab === 'deleted-files'
              ? 'border-b-2 border-blue-500 text-blue-500'
              : 'text-gray-600'
          }`}
        >
          🔍 Deleted Files ({analysisResult?.summary?.deletedFiles || 0})
        </button>
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div>
          {/* Your existing overview content */}
        </div>
      )}

      {activeTab === 'deleted-files' && (
        <DeletedFileViewer analysisId={analysisResult?.analysisId} />
      )}
    </div>
  );
};
```

---

## 🟡 Method 2: Add Button to Dashboard (Alternative)

Add a button that opens deleted files in a modal:

```tsx
import { useState } from 'react';
import DeletedFileViewer from './DeletedFileViewer';

export const ForensicAnalysisDashboard = ({ analysisResult }) => {
  const [showDeletedFiles, setShowDeletedFiles] = useState(false);

  return (
    <div className="space-y-6">
      {/* Your existing content */}

      {/* Add this button near your export buttons */}
      <div className="flex gap-3">
        <button
          onClick={() => setShowDeletedFiles(!showDeletedFiles)}
          className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded flex items-center gap-2"
        >
          🔍 View Recovered Deleted Files
        </button>
      </div>

      {/* Deleted Files Section */}
      {showDeletedFiles && (
        <div className="border rounded-lg p-4 bg-gray-50">
          <DeletedFileViewer analysisId={analysisResult?.analysisId} />
        </div>
      )}
    </div>
  );
};
```

---

## 🔵 Method 3: New Dedicated Page (Best Practice)

Create a new route for deleted files:

**Step 1:** Create new file: `frontend/src/pages/DeletedFilesPage.tsx`

```tsx
import DeletedFileViewer from '@/components/forensics/DeletedFileViewer';
import { useParams } from 'react-router-dom';

export function DeletedFilesPage() {
  const { analysisId } = useParams();

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-3xl font-bold mb-6">🔍 Recovered Deleted Files</h1>
        <DeletedFileViewer analysisId={analysisId} />
      </div>
    </div>
  );
}
```

**Step 2:** Add route to your router:

```tsx
// In App.tsx or your router config
import { DeletedFilesPage } from './pages/DeletedFilesPage';

const routes = [
  // ... existing routes
  {
    path: '/analysis/:analysisId/deleted-files',
    element: <DeletedFilesPage />
  }
];
```

**Step 3:** Add link from dashboard:

```tsx
<a
  href={`/analysis/${analysisResult.analysisId}/deleted-files`}
  className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded"
>
  🔍 View Deleted Files
</a>
```

---

## 🟣 Method 4: Modal/Sidebar (Advanced)

Open deleted files in a modal dialog:

```tsx
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '@/components/ui/dialog';
import DeletedFileViewer from './DeletedFileViewer';

export const ForensicAnalysisDashboard = ({ analysisResult }) => {
  const [isDeletedFilesOpen, setIsDeletedFilesOpen] = useState(false);

  return (
    <>
      <button
        onClick={() => setIsDeletedFilesOpen(true)}
        className="px-4 py-2 bg-orange-600 text-white rounded"
      >
        🔍 View Deleted Files
      </button>

      <Dialog open={isDeletedFilesOpen} onOpenChange={setIsDeletedFilesOpen}>
        <DialogContent className="max-w-4xl h-[90vh]">
          <DialogHeader>
            <DialogTitle>🔍 Recovered Deleted Files</DialogTitle>
          </DialogHeader>
          <div className="overflow-auto flex-1">
            <DeletedFileViewer analysisId={analysisResult?.analysisId} />
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};
```

---

## ✨ Quickest Setup (Copy-Paste Ready)

Here's the **minimal** integration for your current dashboard:

Find this section in your dashboard:

```tsx
<div className="space-y-2">
  {/* existing buttons here */}
</div>
```

Add this import at the top:

```tsx
import DeletedFileViewer from './DeletedFileViewer';
import { useState } from 'react';
```

Add this state:

```tsx
const [showDeleted, setShowDeleted] = useState(false);
```

Add this button in your dashboard:

```tsx
<button
  onClick={() => setShowDeleted(!showDeleted)}
  className="px-3 py-2 bg-orange-600 hover:bg-orange-700 text-white text-sm rounded flex items-center gap-2"
>
  🔍 Deleted Files ({selectedAnalysis?.summary?.deletedFiles || 0})
</button>
```

Add this section after your button:

```tsx
{showDeleted && (
  <div className="border rounded-lg p-4 mt-4">
    <DeletedFileViewer analysisId={selectedAnalysis?.id} />
  </div>
)}
```

---

## 🎯 What You'll See

Once integrated, users can:

✅ **Click button** → See list of deleted files
✅ **Select a file** → View its recovered content
✅ **See file info** → Inode, size, path, modification date
✅ **Copy content** → Copy to clipboard button
✅ **Download** → Download recovered file

---

## 📍 Component Location

The component is ready at:
```
frontend/src/components/forensics/DeletedFileViewer.tsx
```

Just import and use it anywhere!

---

## 🧪 Test It Now

```bash
# Start your app
npm run dev

# Upload a disk image (DD or E01)
# Wait for analysis to complete
# Click the new "Deleted Files" button
# Browse recovere files!
```

---

## Need Help?

- **Component file**: `DeletedFileViewer.tsx`
- **API endpoints**: `/api/files/deleted` and `/api/file/content/<inode>`
- **Documentation**: See `DELETED_FILE_RECOVERY.md`

Choose **Method 1** (tabs) if you want the quickest integration! It takes literally 2 minutes. 🚀
