# MINIMAL COPY-PASTE GUIDE

## 🎯 Exactly 4 Things to Change in `forensic-analysis-dashboard.tsx`

---

## CHANGE #1: Add imports at the very top

**FIND THIS:**
```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import type { AnalysisResultData } from '../../App';
```

**CHANGE TO THIS:**
```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import type { AnalysisResultData } from '../../App';
import Modal from '@/components/ui/Modal';                  // ← ADD THIS
import DeletedFileViewer from './DeletedFileViewer';        // ← ADD THIS
```

---

## CHANGE #2: Add state variable

**FIND THIS:**
```tsx
export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);
```

**CHANGE TO THIS:**
```tsx
export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);
  const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);  // ← ADD THIS
```

---

## CHANGE #3: Add button to UI

**FIND YOUR EXPORT BUTTONS** (search for "Export" or look near the bottom of JSX before the closing `</div>`):

```tsx
<button
  onClick={() => exportReport('pdf')}
  className="..."
>
  📄 Export PDF
</button>
```

**ADD THIS BUTTON RIGHT AFTER/BEFORE:**
```tsx
<button
  onClick={() => setIsDeletedFilesModalOpen(true)}
  className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg flex items-center gap-2 transition-colors font-semibold"
  title="View recovered deleted files from disk image"
>
  🔍 Deleted Files
  {selectedAnalysis?.summary?.deletedFiles ? (
    <span className="ml-1 bg-orange-800 px-2 py-1 rounded text-xs">
      {selectedAnalysis.summary.deletedFiles}
    </span>
  ) : null}
</button>
```

---

## CHANGE #4: Add Modal at the end

**FIND THE VERY LAST `</div>`** (before the component closing):

```tsx
        {/* ... lots of JSX ... */}
      </div>
    );
  };
```

**CHANGE THE LAST `</div>` TO INCLUDE THE MODAL:**
```tsx
        {/* ... lots of JSX ... */}

        {/* ADD THIS MODAL SECTION BEFORE CLOSING DIV */}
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

## ⚡ That's It! 4 Simple Changes

| Change | What | Where |
|--------|------|-------|
| #1 | Add imports | Top of file |
| #2 | Add state variable | Inside component, with other `useState` |
| #3 | Add button | Near export buttons |
| #4 | Add modal | End of JSX, before final `</div>` |

---

## ✅ Verification Checklist

After making changes:

- [ ] App still compiles (`npm run dev` shows no errors)
- [ ] Dashboard still displays
- [ ] New orange button visible below export buttons
- [ ] Button shows deleted file count
- [ ] Click button → Modal appears
- [ ] Click X → Modal closes
- [ ] Click outside modal → Modal closes (backdrop)
- [ ] Inside modal, can browse deleted files
- [ ] Can view file content
- [ ] Can copy/download

---

## 🐛 If Something Breaks

1. **Modal not appearing?**
   - Check #1: Import `Modal from '@/components/ui/Modal'` ✅
   - Check #4: Modal JSX added before closing `</div>` ✅

2. **Button not showing?**
   - Check #2: State variable exists ✅
   - Check #3: Button JSX code copied exactly ✅

3. **DeletedFileViewer not found?**
   - Check #1: Import `DeletedFileViewer from './DeletedFileViewer'` ✅
   - Verify file exists: `frontend/src/components/forensics/DeletedFileViewer.tsx` ✅

4. **Styling looks weird?**
   - App uses Tailwind CSS
   - Modal uses same Tailwind classes as rest of app
   - Should blend in automatically

---

## 📝 Full file locations

- ✅ Modal component: `frontend/src/components/ui/Modal.tsx` (already created)
- ✅ DeletedFileViewer: `frontend/src/components/forensics/DeletedFileViewer.tsx` (already created)
- 📝 Your dashboard: `frontend/src/components/forensics/forensic-analysis-dashboard.tsx` (make 4 changes above)

---

## 🎉 Done!

Your app now has a beautiful modal popup for viewing deleted files!

**To test:**
1. `npm run dev`
2. Upload disk image
3. Wait for analysis
4. Click 🔍 button
5. Modal pops up!
6. Browse deleted files

Enjoy! 🚀
