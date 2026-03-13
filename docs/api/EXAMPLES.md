# 📚 API Usage Examples

Practical examples for using the Forensic Analysis Platform API across different scenarios and programming languages.

---

## 🚀 Quick Start Examples

### Example 1: Complete Forensic Analysis Workflow

**Scenario:** Upload an E01 disk image, analyze it, and export a PDF report.

```javascript
// JavaScript/Node.js
const FormData = require('form-data');
const fs = require('fs');
const fetch = require('node-fetch');

const BASE_URL = 'http://localhost:5001';

async function runForensicAnalysis() {
  // Step 1: Upload E01 image
  const formData = new FormData();
  formData.append('file', fs.createReadStream('./evidence.E01'));
  
  const uploadResponse = await fetch(`${BASE_URL}/api/upload`, {
    method: 'POST',
    body: formData
  });
  const uploadData = await uploadResponse.json();
  console.log('✅ Uploaded:', uploadData.filename);
  
  // Step 2: Start analysis
  const analyzeResponse = await fetch(`${BASE_URL}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ image_path: uploadData.filepath })
  });
  const analyzeData = await analyzeResponse.json();
  const analysisId = analyzeData.analysis_id;
  console.log('🔬 Analysis started:', analysisId);
  
  // Step 3: Poll for completion
  let completed = false;
  while (!completed) {
    await new Promise(resolve => setTimeout(resolve, 5000)); // Wait 5 seconds
    
    const statusResponse = await fetch(
      `${BASE_URL}/api/analysis/${analysisId}/status`
    );
    const status = await statusResponse.json();
    
    console.log(`📊 Progress: ${status.progress}% - ${status.message}`);
    
    if (status.status === 'completed') {
      completed = true;
    } else if (status.status === 'failed') {
      throw new Error('Analysis failed: ' + status.errors.join(', '));
    }
  }
  
  // Step 4: Export PDF report
  const exportResponse = await fetch(`${BASE_URL}/api/export/pdf`);
  const pdfBuffer = await exportResponse.buffer();
  fs.writeFileSync(`report_${analysisId}.pdf`, pdfBuffer);
  console.log('📄 Report exported:', `report_${analysisId}.pdf`);
}

runForensicAnalysis().catch(console.error);
```

**Python Version:**

```python
import requests
import time
from pathlib import Path

BASE_URL = 'http://localhost:5001'

def run_forensic_analysis():
    # Step 1: Upload E01 image
    with open('evidence.E01', 'rb') as f:
        files = {'file': f}
        r = requests.post(f'{BASE_URL}/api/upload', files=files)
        upload_data = r.json()
        print(f"✅ Uploaded: {upload_data['filename']}")
    
    # Step 2: Start analysis
    r = requests.post(f'{BASE_URL}/api/analyze', 
                     json={'image_path': upload_data['filepath']})
    analyze_data = r.json()
    analysis_id = analyze_data['analysis_id']
    print(f"🔬 Analysis started: {analysis_id}")
    
    # Step 3: Poll for completion
    while True:
        time.sleep(5)  # Wait 5 seconds
        
        r = requests.get(f'{BASE_URL}/api/analysis/{analysis_id}/status')
        status = r.json()
        
        print(f"📊 Progress: {status['progress']}% - {status['message']}")
        
        if status['status'] == 'completed':
            break
        elif status['status'] == 'failed':
            raise Exception(f"Analysis failed: {', '.join(status['errors'])}")
    
    # Step 4: Export PDF report
    r = requests.get(f'{BASE_URL}/api/export/pdf')
    Path(f'report_{analysis_id}.pdf').write_bytes(r.content)
    print(f"📄 Report exported: report_{analysis_id}.pdf")

if __name__ == '__main__':
    run_forensic_analysis()
```

---

## 🤖 AI-Powered Evidence Queries (RAG)

### Example 2: Query Evidence Using Natural Language

**Scenario:** Load a forensic report and ask questions about the evidence.

```python
import requests

BASE_URL = 'http://localhost:5001'

def query_evidence():
    # Step 1: Load forensic report for RAG
    r = requests.post(f'{BASE_URL}/api/rag/load-report')
    load_data = r.json()
    print(f"✅ Loaded: {load_data['collection']}")
    
    # Step 2: Ask questions
    questions = [
        "What suspicious files were found?",
        "Were there any deleted files?",
        "What network artifacts were discovered?",
        "List all executable files found",
        "What encrypted files were detected?"
    ]
    
    for question in questions:
        print(f"\n❓ Q: {question}")
        
        r = requests.post(f'{BASE_URL}/api/rag/chat', json={
            'query': question,
            'top_k': 5,
            'use_llm': True
        })
        
        response = r.json()
        
        if response['success']:
            print(f"✅ A: {response['answer']}")
            
            # Show relevant evidence
            print("\n📄 Evidence:")
            for i, ctx in enumerate(response['context'][:3], 1):
                print(f"  {i}. {ctx['text'][:100]}...")
        else:
            print(f"❌ Error: {response.get('error')}")

if __name__ == '__main__':
    query_evidence()
```

**JavaScript Version:**

```javascript
async function queryEvidence() {
  const BASE_URL = 'http://localhost:5001';
  
  // Load report
  const loadResp = await fetch(`${BASE_URL}/api/rag/load-report`, {
    method: 'POST'
  });
  const loadData = await loadResp.json();
  console.log('✅ Loaded:', loadData.collection);
  
  // Ask questions
  const questions = [
    "What suspicious files were found?",
    "Were there any deleted files?",
    "What network artifacts were discovered?"
  ];
  
  for (const question of questions) {
    console.log(`\n❓ Q: ${question}`);
    
    const resp = await fetch(`${BASE_URL}/api/rag/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query: question,
        top_k: 5,
        use_llm: true
      })
    });
    
    const data = await resp.json();
    
    if (data.success) {
      console.log(`✅ A: ${data.answer}`);
      
      // Show evidence
      console.log('\n📄 Evidence:');
      data.context.slice(0, 3).forEach((ctx, i) => {
        console.log(`  ${i + 1}. ${ctx.text.substring(0, 100)}...`);
      });
    } else {
      console.log(`❌ Error: ${data.error}`);
    }
  }
}

queryEvidence().catch(console.error);
```

---

## 🔐 Authentication Flow

### Example 3: Forensic platform user Registration and Login

**Scenario:** Sign up a new user, login, and access protected endpoints.

```python
import requests

BASE_URL = 'http://localhost:5001'
session = requests.Session()  # Maintains cookies across requests

def auth_flow():
    # Step 1: Sign up
    print("📝 Signing up...")
    r = session.post(f'{BASE_URL}/api/auth/signup', json={
        'email': 'forensics@kmit.edu.in',
        'full_name': 'John Doe',
        'department': 'Cyber Forensics'
    })
    
    signup_data = r.json()
    if not signup_data['success']:
        print(f"❌ Signup failed: {signup_data['error']}")
        return
    
    print(f"✅ Account created!")
    print(f"   UID: {signup_data['uid']}")
    print(f"   Password: {signup_data['password']}")
    print(f"   ⚠️  SAVE THIS PASSWORD!")
    
    uid = signup_data['uid']
    
    # Step 2: Login
    print(f"\n🔐 Logging in with UID: {uid}")
    r = session.post(f'{BASE_URL}/api/auth/login', json={'uid': uid})
    
    login_data = r.json()
    if not login_data['success']:
        print(f"❌ Login failed: {login_data['error']}")
        return
    
    print(f"✅ Logged in as: {login_data['email']}")
    
    # Step 3: Access protected endpoint
    print("\n👤 Getting current user info...")
    r = session.get(f'{BASE_URL}/api/auth/me')
    
    me_data = r.json()
    if me_data['logged_in']:
        print(f"✅ Authenticated user:")
        print(f"   UID: {me_data['uid']}")
        print(f"   Email: {me_data['email']}")
        print(f"   Name: {me_data.get('full_name', 'N/A')}")
    else:
        print("❌ Not logged in")
    
    # Step 4: Logout
    print("\n👋 Logging out...")
    r = session.post(f'{BASE_URL}/api/auth/logout')
    print("✅ Logged out successfully")

if __name__ == '__main__':
    auth_flow()
```

**cURL Version:**

```bash
#!/bin/bash

BASE_URL="http://localhost:5001"

# Sign up
echo "📝 Signing up..."
SIGNUP_RESP=$(curl -s -X POST "$BASE_URL/api/auth/signup" \
  -H "Content-Type: application/json" \
  -d '{"email": "forensics@kmit.edu.in", "full_name": "John Doe"}' \
  -c cookies.txt)

echo "$SIGNUP_RESP" | jq '.'

UID=$(echo "$SIGNUP_RESP" | jq -r '.uid')
echo "✅ UID: $UID"

# Login
echo -e "\n🔐 Logging in..."
curl -s -X POST "$BASE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d "{\"uid\": \"$UID\"}" \
  -c cookies.txt -b cookies.txt | jq '.'

# Get current user
echo -e "\n👤 Getting user info..."
curl -s -X GET "$BASE_URL/api/auth/me" \
  -b cookies.txt | jq '.'

# Logout
echo -e "\n👋 Logging out..."
curl -s -X POST "$BASE_URL/api/auth/logout" \
  -b cookies.txt | jq '.'
```

---

## ☁️ Supabase Cloud Storage

### Example 4: Save and Retrieve Reports from Cloud

**Scenario:** Complete analysis, save to Supabase, list all reports, retrieve specific report.

```javascript
const fetch = require('node-fetch');

const BASE_URL = 'http://localhost:5001';

async function cloudStorageDemo() {
  // Check Supabase status
  console.log('🔌 Checking Supabase connection...');
  let resp = await fetch(`${BASE_URL}/api/supabase/status`);
  let status = await resp.json();
  
  if (!status.configured) {
    console.log('❌ Supabase not configured');
    console.log('💡 Set SUPABASE_URL and SUPABASE_KEY in .env');
    return;
  }
  
  console.log('✅ Supabase connected');
  
  // List all saved reports
  console.log('\n📋 Listing saved reports...');
  resp = await fetch(`${BASE_URL}/api/supabase/reports`);
  const reports = await resp.json();
  
  if (reports.success && reports.count > 0) {
    console.log(`Found ${reports.count} reports:`);
    reports.reports.forEach((report, i) => {
      console.log(`  ${i + 1}. ${report.analysis_id} - ${report.image_name}`);
      console.log(`     Files: ${report.total_files}, Suspicious: ${report.suspicious_files}`);
      console.log(`     Created: ${report.created_at}`);
    });
    
    // Get specific report
    const firstReportId = reports.reports[0].analysis_id;
    console.log(`\n📄 Fetching report: ${firstReportId}`);
    
    resp = await fetch(`${BASE_URL}/api/supabase/reports/${firstReportId}`);
    const reportDetail = await resp.json();
    
    if (reportDetail.success) {
      console.log('✅ Report retrieved:');
      console.log(JSON.stringify(reportDetail.report.report_data, null, 2));
    }
  } else {
    console.log('No reports found');
  }
}

cloudStorageDemo().catch(console.error);
```

---

## 🔄 Real-Time Status Monitoring

### Example 5: Monitor Analysis Progress with WebSocket Alternative

**Scenario:** Long-polling for real-time progress updates.

```python
import requests
import time
from datetime import datetime

BASE_URL = 'http://localhost:5001'

def monitor_analysis(analysis_id: str):
    """Monitor analysis progress with real-time updates"""
    
    print(f"📊 Monitoring analysis: {analysis_id}\n")
    
    last_progress = -1
    start_time = datetime.now()
    
    while True:
        # Fetch current status
        r = requests.get(f'{BASE_URL}/api/analysis/{analysis_id}/status')
        status = r.json()
        
        # Update display if progress changed
        if status['progress'] != last_progress:
            elapsed = (datetime.now() - start_time).seconds
            
            # Progress bar
            bar_length = 50
            filled = int(bar_length * status['progress'] / 100)
            bar = '█' * filled + '░' * (bar_length - filled)
            
            print(f"\r[{bar}] {status['progress']}% | {status['message']} | {elapsed}s", end='')
            
            last_progress = status['progress']
        
        # Check completion
        if status['status'] == 'completed':
            print("\n\n✅ Analysis completed!")
            break
        elif status['status'] == 'failed':
            print(f"\n\n❌ Analysis failed!")
            for error in status['errors']:
                print(f"   Error: {error}")
            break
        
        # Errors during analysis
        if status['errors']:
            print(f"\n⚠️  Warnings:")
            for error in status['errors']:
                print(f"   - {error}")
        
        time.sleep(1)  # Poll every second

# Example usage
if __name__ == '__main__':
    # Start an analysis first
    r = requests.post(f'{BASE_URL}/api/analyze', json={
        'image_path': '/uploads/evidence.E01'
    })
    analysis_id = r.json()['analysis_id']
    
    # Monitor it
    monitor_analysis(analysis_id)
```

---

## 🧪 Batch Processing

### Example 6: Analyze Multiple Evidence Files

**Scenario:** Batch analyze multiple disk images and generate combined report.

```python
import requests
import concurrent.futures
from pathlib import Path

BASE_URL = 'http://localhost:5001'

def analyze_single_file(file_path: str):
    """Analyze a single evidence file"""
    print(f"📤 Uploading: {file_path}")
    
    # Upload
    with open(file_path, 'rb') as f:
        files = {'file': f}
        r = requests.post(f'{BASE_URL}/api/upload', files=files)
        upload_data = r.json()
    
    # Analyze
    r = requests.post(f'{BASE_URL}/api/analyze', json={
        'image_path': upload_data['filepath']
    })
    analysis_id = r.json()['analysis_id']
    
    print(f"🔬 Started analysis: {analysis_id}")
    
    # Wait for completion
    while True:
        r = requests.get(f'{BASE_URL}/api/analysis/{analysis_id}/status')
        status = r.json()
        
        if status['status'] == 'completed':
            print(f"✅ Completed: {analysis_id}")
            return {
                'file': file_path,
                'analysis_id': analysis_id,
                'results': status['results']
            }
        elif status['status'] == 'failed':
            print(f"❌ Failed: {analysis_id}")
            return None
        
        time.sleep(5)

def batch_analyze(evidence_files: list):
    """Batch analyze multiple evidence files"""
    print(f"🚀 Starting batch analysis of {len(evidence_files)} files\n")
    
    # Sequential processing (server may not support parallel)
    results = []
    for file_path in evidence_files:
        result = analyze_single_file(file_path)
        if result:
            results.append(result)
    
    # Generate combined report
    print(f"\n📊 Batch Analysis Complete")
    print(f"   Total files: {len(evidence_files)}")
    print(f"   Successful: {len(results)}")
    print(f"   Failed: {len(evidence_files) - len(results)}")
    
    return results

# Example usage
if __name__ == '__main__':
    evidence_files = [
        'evidence1.E01',
        'evidence2.DD',
        'evidence3.RAW'
    ]
    
    results = batch_analyze(evidence_files)
    
    # Export all reports
    for result in results:
        print(f"\n📄 Exporting report for {result['analysis_id']}...")
        r = requests.get(f'{BASE_URL}/api/export/pdf')
        Path(f"report_{result['analysis_id']}.pdf").write_bytes(r.content)
```

---

## 🎨 React/TypeScript Frontend Example

### Example 7: React Component for Evidence Upload

```tsx
// src/components/EvidenceUpload.tsx
import React, { useState } from 'react';

interface UploadResponse {
  success: boolean;
  filename?: string;
  filepath?: string;
  error?: string;
}

const EvidenceUpload: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState<UploadResponse | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setUploading(true);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://localhost:5001/api/upload', {
        method: 'POST',
        body: formData
      });

      const data: UploadResponse = await response.json();
      setResult(data);

      if (data.success) {
        // Start analysis automatically
        await startAnalysis(data.filepath!);
      }
    } catch (error) {
      setResult({
        success: false,
        error: error instanceof Error ? error.message : 'Upload failed'
      });
    } finally {
      setUploading(false);
    }
  };

  const startAnalysis = async (imagePath: string) => {
    const response = await fetch('http://localhost:5001/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ image_path: imagePath })
    });

    const data = await response.json();
    console.log('Analysis started:', data.analysis_id);
    // Navigate to analysis page or show progress
  };

  return (
    <div className="evidence-upload">
      <h2>Upload Evidence</h2>
      
      <input
        type="file"
        accept=".e01,.dd,.raw,.img,.iso,.bin,.dmg"
        onChange={handleFileChange}
        disabled={uploading}
      />

      <button
        onClick={handleUpload}
        disabled={!file || uploading}
      >
        {uploading ? 'Uploading...' : 'Upload and Analyze'}
      </button>

      {result && (
        <div className={result.success ? 'success' : 'error'}>
          {result.success ? (
            <>
              ✅ Uploaded: {result.filename}
              <br />
              Analysis started...
            </>
          ) : (
            <>
              ❌ Error: {result.error}
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default EvidenceUpload;
```

---

## 📱 Testing with Postman

### Example 8: Postman Collection Setup

**Import OpenAPI spec:**
1. Open Postman
2. File → Import
3. Select `docs/api/openapi.yaml`
4. All endpoints imported automatically

**Or create manual collection:**

```json
{
  "info": {
    "name": "Forensic Analysis Platform",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "item": [
    {
      "name": "Upload Evidence",
      "request": {
        "method": "POST",
        "header": [],
        "body": {
          "mode": "formdata",
          "formdata": [
            {
              "key": "file",
              "type": "file",
              "src": "/path/to/evidence.E01"
            }
          ]
        },
        "url": {
          "raw": "http://localhost:5001/api/upload",
          "protocol": "http",
          "host": ["localhost"],
          "port": "5000",
          "path": ["api", "upload"]
        }
      }
    },
    {
      "name": "Start Analysis",
      "request": {
        "method": "POST",
        "header": [
          {
            "key": "Content-Type",
            "value": "application/json"
          }
        ],
        "body": {
          "mode": "raw",
          "raw": "{\n  \"image_path\": \"/uploads/evidence.E01\"\n}"
        },
        "url": {
          "raw": "http://localhost:5001/api/analyze",
          "protocol": "http",
          "host": ["localhost"],
          "port": "5000",
          "path": ["api", "analyze"]
        }
      }
    }
  ]
}
```

---

## 🔧 Error Handling

### Example 9: Robust Error Handling

```python
import requests
from typing import Optional, Dict, Any

class ForensicAPIClient:
    def __init__(self, base_url: str = 'http://localhost:5001'):
        self.base_url = base_url
        self.session = requests.Session()
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response with proper error handling"""
        try:
            data = response.json()
        except ValueError:
            raise Exception(f"Invalid JSON response: {response.text}")
        
        if response.status_code >= 400:
            error_msg = data.get('error', 'Unknown error')
            raise Exception(f"API Error ({response.status_code}): {error_msg}")
        
        return data
    
    def upload_file(self, file_path: str) -> Dict[str, Any]:
        """Upload evidence file with error handling"""
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = self.session.post(
                    f'{self.base_url}/api/upload',
                    files=files,
                    timeout=300  # 5 minute timeout for large files
                )
                return self._handle_response(response)
        except FileNotFoundError:
            raise Exception(f"File not found: {file_path}")
        except requests.Timeout:
            raise Exception("Upload timeout - file may be too large")
        except requests.ConnectionError:
            raise Exception("Cannot connect to API server")
    
    def start_analysis(self, image_path: str) -> str:
        """Start analysis and return analysis ID"""
        response = self.session.post(
            f'{self.base_url}/api/analyze',
            json={'image_path': image_path},
            timeout=30
        )
        data = self._handle_response(response)
        return data['analysis_id']
    
    def wait_for_completion(
        self, 
        analysis_id: str,
        max_wait: int = 3600,  # 1 hour
        poll_interval: int = 5
    ) -> Dict[str, Any]:
        """Wait for analysis to complete"""
        import time
        
        elapsed = 0
        while elapsed < max_wait:
            response = self.session.get(
                f'{self.base_url}/api/analysis/{analysis_id}/status'
            )
            status = self._handle_response(response)
            
            if status['status'] == 'completed':
                return status['results']
            elif status['status'] == 'failed':
                errors = ', '.join(status.get('errors', ['Unknown error']))
                raise Exception(f"Analysis failed: {errors}")
            
            time.sleep(poll_interval)
            elapsed += poll_interval
        
        raise Exception(f"Analysis timeout after {max_wait} seconds")

# Usage
if __name__ == '__main__':
    client = ForensicAPIClient()
    
    try:
        # Upload
        upload_result = client.upload_file('evidence.E01')
        print(f"✅ Uploaded: {upload_result['filename']}")
        
        # Analyze
        analysis_id = client.start_analysis(upload_result['filepath'])
        print(f"🔬 Analysis ID: {analysis_id}")
        
        # Wait
        results = client.wait_for_completion(analysis_id)
        print(f"✅ Complete: {results}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
```

---

## 📚 Additional Resources

- **OpenAPI Spec:** `docs/api/openapi.yaml`
- **Interactive Docs:** `docs/api/index.html`
- **API Reference:** `docs/api/README.md`
- **Main README:** `README.md`

---

**Last Updated:** March 2026  
**API Version:** 1.0.0
