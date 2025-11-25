# Study Material Generator - Complete Guide

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Dependencies

```bash
cd d:\BFS_Session
app\.venv\Scripts\activate
pip install -r requirements.txt
```

**Fix Pinecone Error (if needed):**
```bash
pip uninstall pinecone-client -y
pip install -r requirements.txt
```

### Step 2: Configure API Keys

Create `.env` file in `d:\BFS_Session\.env`:

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
PINECONE_API_KEY=your-pinecone-key-here
PINECONE_ENVIRONMENT=
```

Get API Keys:
- Anthropic: https://console.anthropic.com/settings/keys
- Pinecone: https://app.pinecone.io/

### Step 3: Start Server

```bash
start.bat
```

Open browser: **http://localhost:8000**

---

## 📁 Project Structure

```
d:\BFS_Session\              # ← Project root (run from here!)
├── app\
│   ├── .venv\               # Virtual environment
│   ├── main.py              # FastAPI application
│   ├── config.py
│   ├── models\schemas.py
│   └── services\
│       ├── document_processor.py
│       ├── vector_store.py
│       └── ai_generator.py
├── static\                  # ← Frontend files (NOT "frontend")
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── uploads\                 # Uploaded documents
├── logs\                    # Application logs
├── .env                     # ← Your API keys (in root)
├── requirements.txt
├── start.bat
├── check_setup.py
└── test_endpoints.py
```

**Key Points:**
- `.env` location: `d:\BFS_Session\.env` (project root)
- Frontend folder: `static\` (not `frontend\`)
- Virtual environment: `d:\BFS_Session\app\.venv`
- Always run from: `d:\BFS_Session` (project root)

---

## 🎯 Running the Application

### Method 1: Batch File (Easiest)

```bash
start.bat
```

### Method 2: Manual

```bash
cd d:\BFS_Session
app\.venv\Scripts\activate
python -m app.main
```

### Method 3: Direct Python

```bash
cd d:\BFS_Session
app\.venv\Scripts\python.exe -m app.main
```

Server will be at: **http://localhost:8000**

---

## 🎨 Using the Frontend

### 5 Tabs Available:

#### 📤 Tab 1: Upload Document

**How to Upload:**
1. Click upload area or drag & drop file
2. Select PDF, DOCX, or TXT file (max 10MB)
3. Click "Upload" button
4. Wait for progress bar
5. Success message shows Document ID

**Supported Formats:** PDF, DOCX, TXT

#### ✨ Tab 2: Generate Materials

**Steps:**
1. Select uploaded document
2. Choose content type:
   - Multiple Choice Questions
   - Short Answer Questions
   - Flashcards
   - Study Notes
   - Summary
   - Exam Questions
   - Key Concepts
3. Select learning level (Beginner/Intermediate/Advanced)
4. Set number of items (5-20 recommended)
5. Optional: Add topic filter
6. Optional: Add custom instructions
7. Click "Generate Materials"
8. Wait 15-45 seconds

**Generation Time:**
- 5 items: ~15 seconds
- 10 items: ~30 seconds
- 20 items: ~45 seconds

#### 🔍 Tab 3: Search

**How to Search:**
1. Enter your question
2. Optional: Filter by document
3. Click "Search"
4. View results with relevance scores

**Example Queries:**
- "What is machine learning?"
- "Explain photosynthesis"
- "Key concepts in chapter 3"

#### 📁 Tab 4: My Documents

**Features:**
- View all uploaded documents
- See metadata and upload date
- Delete documents
- View document details

#### 💓 Tab 5: Health Check

**System Status:**
- API Server: Shows "Online" when running
- Pinecone: Connection status
- AI Provider: Active status
- System Statistics

Click "Run Health Check" to verify.

---

## 🧪 Testing the System

### Automated Test

```bash
python test_endpoints.py
```

**Tests:**
1. ✅ Frontend access
2. ✅ Health check
3. ✅ Document upload
4. ✅ List documents
5. ✅ Generate MCQs
6. ✅ Generate flashcards
7. ✅ Semantic search
8. ✅ System stats

**Expected Output:**
```
✅ Frontend Access
✅ Health Check (Status: healthy)
✅ Document Upload (Chunks created: 28)
✅ List Documents (1 document)
✅ Generate MCQs (Generated 5 items)
✅ Semantic Search (Found 3 results)

🎉 All tests passed!
```

### Manual Test

```bash
# 1. Create test file
echo "Machine learning is a subset of AI" > test.txt

# 2. Upload via frontend at http://localhost:8000

# 3. Generate MCQs (5 items, Intermediate)

# 4. Search: "What is machine learning?"
```

---

## 🐛 Troubleshooting

### Issue 1: Server Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
cd d:\BFS_Session
app\.venv\Scripts\activate
pip install -r requirements.txt
```

---

**Error:** `pinecone-client package renamed`

**Solution:**
```bash
pip uninstall pinecone-client -y
pip install pinecone>=5.0.0
```

---

**Error:** `Cannot find module 'app'`

**Solution:**
```bash
# Ensure you're in project root
cd d:\BFS_Session
python -m app.main
```

---

### Issue 2: Health Check Fails

**Error:** `ANTHROPIC_API_KEY not found`

**Solution:**
1. Check `.env` exists: `dir .env`
2. Open: `notepad .env`
3. Verify format: `ANTHROPIC_API_KEY=sk-ant-...` (no spaces)
4. Restart server

---

**Error:** `Pinecone connection failed`

**Solution:**
1. Verify PINECONE_API_KEY is correct
2. Ensure PINECONE_ENVIRONMENT is EMPTY
3. Restart server

---

### Issue 3: Upload Not Working

**Problem:** Click upload area, nothing happens

**Solution 1:** Check browser console (F12)
```javascript
// Should see:
Upload initialized {uploadArea: ..., fileInput: ...}
Upload area clicked <div#uploadArea>
```

**Solution 2:** Hard refresh
- Press `Ctrl + Shift + R`

**Solution 3:** Manual trigger
```javascript
// In browser console (F12):
document.getElementById('fileInput').click()
```

---

### Issue 4: Generation Fails

**Error:** `Generation timeout`

**Solutions:**
1. Reduce number of items to 5
2. Check API key quota
3. Check internet connection
4. View logs: `type logs\app.log`

---

**Error:** `Document not found`

**Solution:**
1. Go to "My Documents" tab
2. Verify document exists
3. Re-upload if needed

---

### Issue 5: Status Shows "Ready" but API Fails

**Problem:** Frontend loads but API calls don't work

**Solution:**
1. Verify server running: `netstat -an | find "8000"`
2. Check http://localhost:8000/health
3. Restart: `start.bat`

---

## 📊 API Reference

### Main Endpoints

**Health Check:**
```
GET /health
Response: {"status": "healthy", "pinecone": true, "ai_provider": true}
```

**Upload Document:**
```
POST /upload
Content-Type: multipart/form-data
Response: {"document_id": "doc_123", "chunks_created": 28}
```

**Generate Materials:**
```
POST /generate
Body: {
  "document_id": "doc_123",
  "content_type": "mcq",
  "learning_level": "intermediate",
  "num_items": 5
}
```

**Search:**
```
POST /search
Body: {"query": "What is machine learning?", "top_k": 5}
```

**List Documents:**
```
GET /documents
```

**Full API Documentation:** http://localhost:8000/docs

---

## 🎯 Common Workflows

### Workflow 1: Exam Preparation

```
1. Upload textbook chapter (PDF)
2. Generate "Key Concepts" (10 items)
3. Generate "Exam Questions" (15 items, Advanced)
4. Generate "Flashcards" (20 items)
5. Use Search for specific topics
```

### Workflow 2: Quick Review

```
1. Upload lecture notes (DOCX)
2. Generate "Summary"
3. Generate "Flashcards" (10 items)
4. Practice with flashcards
```

### Workflow 3: Homework Help

```
1. Upload assignment (PDF)
2. Search for specific questions
3. Generate "Study Notes" for context
4. Generate "Short Answer Questions" for practice
```

---

## 🔧 Configuration

### Environment Variables (.env file)

```env
# Required
ANTHROPIC_API_KEY=sk-ant-...          # Claude API key
PINECONE_API_KEY=...                  # Pinecone API key

# Optional
PINECONE_ENVIRONMENT=                 # Leave EMPTY for serverless
INDEX_NAME=study-materials            # Index name
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
AI_PROVIDER=anthropic                 # or "openai"
OPENAI_API_KEY=sk-...                 # If using OpenAI
```

### Customization

**Change UI Colors (static/styles.css):**
```css
:root {
    --primary-color: #6366f1;    /* Change this */
}
```

**Modify AI Prompts (app/services/ai_generator.py):**
Edit system prompts for different content types and learning levels.

---

## 💡 Performance Tips

1. **Upload:** Keep files under 5MB
2. **Generate:** Start with 5 items, increase gradually
3. **Search:** Be specific for better results
4. **Browser:** Chrome or Firefox recommended
5. **Cache:** Clear browser cache if CSS doesn't update

---

## 📝 File Locations Summary

| Item | Location |
|------|----------|
| Configuration | `d:\BFS_Session\.env` |
| Backend Code | `d:\BFS_Session\app\` |
| Frontend Files | `d:\BFS_Session\static\` |
| Uploaded Files | `d:\BFS_Session\uploads\` |
| Log Files | `d:\BFS_Session\logs\app.log` |
| Start Script | `d:\BFS_Session\start.bat` |

---

## ✅ Pre-Flight Checklist

Before using, verify:

- [ ] Virtual environment activated
- [ ] Dependencies installed: `pip list`
- [ ] `.env` file exists with API keys
- [ ] `python check_setup.py` shows all green
- [ ] Server starts: `start.bat`
- [ ] http://localhost:8000 loads
- [ ] Health check shows "Online"
- [ ] Can upload test document
- [ ] Can generate materials
- [ ] Can search successfully

---

## 🚀 Quick Command Reference

```bash
# Setup (one-time)
cd d:\BFS_Session
app\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env                    # Add API keys

# Daily Usage
start.bat                       # Start server

# Testing
python check_setup.py           # Verify configuration
python test_endpoints.py        # Test all features

# Debugging
type logs\app.log               # View logs
netstat -an | find "8000"       # Check if server running
```

---

## 📞 Getting Help

### Debug Steps

1. **Check setup:** `python check_setup.py`
2. **Test endpoints:** `python test_endpoints.py`
3. **View logs:** `type logs\app.log`
4. **Check health:** http://localhost:8000/health
5. **Browser console:** Press F12, check for errors

### Common Errors

| Error | Solution |
|-------|----------|
| "Connection refused" | Run `start.bat` |
| "Module not found" | `pip install -r requirements.txt` |
| "API key invalid" | Check `.env` file |
| "Document not found" | Re-upload document |
| "Generation timeout" | Reduce num_items to 5 |

---

## 🎉 You're Ready!

**Start the server:**
```bash
start.bat
```

**Open browser:**
```
http://localhost:8000
```

**Happy studying! 📚✨**

---

## 📌 Important Notes

1. **Frontend folder is `static\`** (not `frontend\`)
2. **Always run from project root** (`d:\BFS_Session`)
3. **`.env` file goes in project root** (not in app folder)
4. **Virtual environment is in** `app\.venv`
5. **Pinecone package is `pinecone`** (not `pinecone-client`)
6. **PINECONE_ENVIRONMENT should be EMPTY** for new accounts

---

**Last Updated:** 2025-01-23
**Python:** 3.9+
**Pinecone Package:** pinecone>=5.0.0
**Frontend Location:** `static/` folder
