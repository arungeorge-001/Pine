# Complete Prompt: Study Material Generator with FastAPI

Create a **Study Material Generator** application using Python FastAPI with a modern HTML/CSS/JavaScript frontend. This tool processes documents (PDF, DOCX, TXT), stores them in Pinecone vector database, and generates various study materials using Anthropic Claude AI.

---

## 📋 Technical Stack

### Backend:
- **FastAPI** (latest) - REST API framework
- **Python 3.9+**
- **Anthropic Claude API** - AI content generation (model: `claude-3-5-sonnet-20240620`)
- **Pinecone** - Vector database (serverless)
- **Sentence Transformers** - Text embeddings (`all-MiniLM-L6-v2`, 384 dimensions)
- **PyPDF2 & pdfplumber** - PDF processing
- **python-docx** - DOCX processing

### Frontend:
- **Vanilla JavaScript** (no frameworks)
- **Modern CSS** with gradients, animations, and transitions
- **Font Awesome** icons
- **Responsive design**

---

## 📁 Project Structure

```
project_root/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application
│   ├── config.py                  # Configuration management
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic models
│   └── services/
│       ├── __init__.py
│       ├── document_processor.py  # Document parsing & chunking
│       ├── vector_store.py        # Pinecone integration
│       └── ai_generator.py        # AI content generation
├── static/                        # Frontend files
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── uploads/                       # Document storage
├── logs/                          # Application logs
├── .env                           # Environment variables
├── .env.example                   # Environment template
├── requirements.txt               # Python dependencies
├── start.bat                      # Windows startup script
├── check_setup.py                 # Setup verification
├── test_endpoints.py              # API testing
└── EXECUTION_GUIDE.md             # User documentation
```

---

## 🎯 Core Functionalities

### 1. Document Upload & Processing
- Accept PDF, DOCX, TXT files (max 10MB)
- Extract text from documents
- Chunk text with overlap (1000 chars, 200 overlap)
- Generate embeddings using sentence-transformers
- Store chunks in Pinecone with metadata

### 2. AI Content Generation (7 Types)
Generate study materials at 3 learning levels (Beginner, Intermediate, Advanced):
1. **Multiple Choice Questions (MCQ)** - 4 options with correct answer and explanation
2. **Short Answer Questions** - Open-ended questions with sample answers
3. **Flashcards** - Front/back format
4. **Study Notes** - Structured notes with key points
5. **Summary** - Concise overview
6. **Exam Questions** - Comprehensive exam-style questions
7. **Key Concepts** - Important concepts with definitions

### 3. Semantic Search
- Vector similarity search using Pinecone
- Return relevant document chunks with scores
- Filter by specific documents (optional)

### 4. Document Management
- List all uploaded documents
- View document metadata
- Delete documents
- Track upload dates and chunk counts

### 5. Health Monitoring
- API server status
- Pinecone connection check
- AI provider verification
- System statistics

---

## 🔧 Implementation Details

### **requirements.txt** (Use >= for all packages)
```txt
fastapi>=0.115.0
uvicorn[standard]>=0.30.0
python-dotenv>=1.0.0
pydantic>=2.8.0
pydantic-settings>=2.4.0
anthropic>=0.39.0
openai>=1.50.0
pinecone>=5.0.0
sentence-transformers>=3.1.0
PyPDF2>=3.0.0
pdfplumber>=0.11.0
python-docx>=1.1.0
python-multipart>=0.0.9
loguru>=0.7.2
```

### **.env Configuration**
```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# AI Provider
AI_PROVIDER=anthropic

# Anthropic Configuration (CRITICAL: Use this exact model)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_MODEL=claude-3-5-sonnet-20240620

# OpenAI Configuration (optional alternative)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=
PINECONE_INDEX_NAME=study-materials
PINECONE_DIMENSION=384

# Application Settings
MAX_FILE_SIZE_MB=50
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
DEFAULT_LEARNING_LEVEL=intermediate
LOG_LEVEL=INFO
```

---

## 🏗️ Backend Implementation

### **app/config.py**
```python
from pydantic_settings import BaseSettings
from pathlib import Path
from dotenv import load_dotenv

def find_env_file():
    """Find .env file in multiple locations"""
    possible_locations = [
        Path.cwd() / ".env",
        Path(__file__).parent.parent / ".env",
        Path(__file__).parent / ".env",
    ]
    for env_path in possible_locations:
        if env_path.exists():
            return str(env_path)
    return ".env"

load_dotenv(find_env_file())

class Settings(BaseSettings):
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # AI Provider
    ai_provider: str = "anthropic"

    # OpenAI Configuration
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"

    # Anthropic Configuration
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-20240620"

    # Pinecone Configuration
    pinecone_api_key: str = ""
    pinecone_environment: str = ""
    pinecone_index_name: str = "study-materials"
    pinecone_dimension: int = 384

    # Application Settings
    max_file_size_mb: int = 50
    chunk_size: int = 1000
    chunk_overlap: int = 200
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    default_learning_level: str = "intermediate"
    log_level: str = "INFO"

    class Config:
        env_file = find_env_file()
        case_sensitive = False

settings = Settings()
```

### **app/models/schemas.py**
```python
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum

class ContentType(str, Enum):
    MCQ = "mcq"
    SHORT_ANSWER = "short_answer"
    FLASHCARD = "flashcard"
    STUDY_NOTES = "study_notes"
    SUMMARY = "summary"
    EXAM_QUESTIONS = "exam_questions"
    KEY_CONCEPTS = "key_concepts"

class LearningLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    file_size: int
    chunks_created: int
    message: str

class GenerateContentRequest(BaseModel):
    document_id: str
    content_type: ContentType
    learning_level: LearningLevel
    num_items: int = 10
    topic: Optional[str] = None
    custom_instructions: Optional[str] = None

class GeneratedContent(BaseModel):
    success: bool
    content_type: str
    learning_level: str
    content: List[Dict[str, Any]]
    num_items: int

class SearchRequest(BaseModel):
    query: str
    top_k: int = 5
    document_id: Optional[str] = None

class SearchResult(BaseModel):
    text: str
    score: float
    document_id: str
    metadata: Dict[str, Any]

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]

class HealthResponse(BaseModel):
    status: str
    pinecone: bool
    ai_provider: bool

class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    upload_date: str
    file_size: int
    chunks: int
```

### **app/main.py** - Core FastAPI Application
```python
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uuid
from datetime import datetime
from loguru import logger
from typing import List
from pathlib import Path

from app.config import settings
from app.models.schemas import *
from app.services.document_processor import DocumentProcessor
from app.services.vector_store import vector_store
from app.services.ai_generator import content_generator

# Configure logging
logger.add(
    "logs/app.log",
    rotation="500 MB",
    level=settings.log_level,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)

# Initialize FastAPI app
app = FastAPI(
    title="Study Material Generator API",
    description="AI-powered tool for generating study materials from documents",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
document_processor = DocumentProcessor(
    chunk_size=settings.chunk_size,
    chunk_overlap=settings.chunk_overlap
)

# In-memory storage for document metadata
documents_db = {}

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting Study Material Generator API")
    logger.info(f"AI Provider: {settings.ai_provider}")
    logger.info(f"Pinecone Index: {settings.pinecone_index_name}")

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - Serve the frontend"""
    static_dir = Path(__file__).parent.parent / "static"
    index_file = static_dir / "index.html"

    if index_file.exists():
        return FileResponse(str(index_file))

    return {
        "message": "Study Material Generator API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    pinecone_status = vector_store.health_check()
    ai_status = True  # Can add AI provider check here

    return HealthResponse(
        status="healthy" if pinecone_status and ai_status else "degraded",
        pinecone=pinecone_status,
        ai_provider=ai_status
    )

@app.post("/upload", response_model=DocumentUploadResponse, tags=["Documents"])
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a document"""
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_ext = Path(file.filename).suffix.lower()

        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {file_ext} not supported. Use: {', '.join(allowed_extensions)}"
            )

        # Create uploads directory
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)

        # Generate unique document ID
        doc_id = f"doc_{uuid.uuid4().hex[:12]}"

        # Save file
        file_path = upload_dir / f"{doc_id}_{file.filename}"
        content = await file.read()

        # Check file size
        file_size = len(content)
        if file_size > settings.max_file_size_mb * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
            )

        with open(file_path, "wb") as f:
            f.write(content)

        # Process document
        text = document_processor.extract_text(str(file_path), file_ext)
        chunks = document_processor.chunk_text(text)

        # Store in Pinecone
        num_chunks = vector_store.add_document(doc_id, chunks, {
            "filename": file.filename,
            "upload_date": datetime.now().isoformat(),
            "file_size": file_size
        })

        # Store metadata
        documents_db[doc_id] = {
            "document_id": doc_id,
            "filename": file.filename,
            "upload_date": datetime.now().isoformat(),
            "file_size": file_size,
            "chunks": num_chunks,
            "file_path": str(file_path)
        }

        logger.info(f"Document uploaded: {doc_id} - {file.filename}")

        return DocumentUploadResponse(
            document_id=doc_id,
            filename=file.filename,
            file_size=file_size,
            chunks_created=num_chunks,
            message="Document uploaded and processed successfully"
        )

    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )

@app.post("/generate", response_model=GeneratedContent, tags=["Generation"])
async def generate_content(request: GenerateContentRequest):
    """Generate study materials from a document"""
    try:
        if request.document_id not in documents_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        # Retrieve document chunks
        doc_chunks = vector_store.get_document_text(request.document_id)

        if not doc_chunks:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No content found for document"
            )

        # Generate content
        content = content_generator.generate_content(
            content_type=request.content_type,
            source_text=" ".join(doc_chunks),
            learning_level=request.learning_level,
            num_items=request.num_items,
            custom_instructions=request.custom_instructions
        )

        logger.info(f"Generated {request.content_type} for {request.document_id}")

        return GeneratedContent(
            success=True,
            content_type=request.content_type.value,
            learning_level=request.learning_level.value,
            content=content,
            num_items=len(content)
        )

    except Exception as e:
        logger.error(f"Generation error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating content: {str(e)}"
        )

@app.post("/search", response_model=SearchResponse, tags=["Search"])
async def search_documents(request: SearchRequest):
    """Semantic search across documents"""
    try:
        results = vector_store.search(
            query=request.query,
            top_k=request.top_k,
            document_id=request.document_id
        )

        search_results = [
            SearchResult(
                text=r["text"],
                score=r["score"],
                document_id=r["metadata"]["document_id"],
                metadata=r["metadata"]
            )
            for r in results
        ]

        return SearchResponse(
            query=request.query,
            results=search_results
        )

    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error performing search: {str(e)}"
        )

@app.get("/documents", tags=["Documents"])
async def list_documents():
    """List all uploaded documents"""
    return {"documents": list(documents_db.values())}

@app.delete("/documents/{document_id}", tags=["Documents"])
async def delete_document(document_id: str):
    """Delete a document"""
    if document_id not in documents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Delete from Pinecone
    vector_store.delete_document(document_id)

    # Delete file
    doc_info = documents_db[document_id]
    file_path = Path(doc_info["file_path"])
    if file_path.exists():
        file_path.unlink()

    # Remove from DB
    del documents_db[document_id]

    logger.info(f"Document deleted: {document_id}")

    return {"message": "Document deleted successfully"}

@app.get("/stats", tags=["Stats"])
async def get_stats():
    """Get system statistics"""
    return {
        "total_documents": len(documents_db),
        "total_vectors": vector_store.get_index_stats()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
```

### **app/services/document_processor.py**
```python
from typing import List
import PyPDF2
import pdfplumber
from docx import Document
from pathlib import Path

class DocumentProcessor:
    """Process and chunk documents"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text from various file formats"""
        if file_type == '.pdf':
            return self._extract_from_pdf(file_path)
        elif file_type == '.docx':
            return self._extract_from_docx(file_path)
        elif file_type == '.txt':
            return self._extract_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        text = ""
        try:
            # Try pdfplumber first (better for complex PDFs)
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except:
            # Fallback to PyPDF2
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"

        return text.strip()

    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        doc = Document(file_path)
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text.strip()

    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            return file.read().strip()

    def chunk_text(self, text: str) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size

            # Find the last sentence boundary
            if end < text_length:
                for char in ['.', '!', '?', '\n']:
                    last_boundary = text.rfind(char, start, end)
                    if last_boundary != -1:
                        end = last_boundary + 1
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - self.chunk_overlap if end < text_length else text_length

        return chunks
```

### **app/services/vector_store.py**
```python
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
from loguru import logger
from app.config import settings

class VectorStore:
    """Pinecone vector store manager"""

    def __init__(self):
        self.pc = Pinecone(api_key=settings.pinecone_api_key)
        self.index_name = settings.pinecone_index_name
        self.dimension = settings.pinecone_dimension
        self.model = SentenceTransformer(settings.embedding_model)
        self.index = None
        self._initialize_index()

    def _initialize_index(self):
        """Initialize or connect to Pinecone index"""
        try:
            # Check if index exists
            existing_indexes = self.pc.list_indexes()

            if self.index_name not in [idx['name'] for idx in existing_indexes]:
                logger.info(f"Creating new index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=self.dimension,
                    metric='cosine',
                    spec=ServerlessSpec(cloud='aws', region='us-east-1')
                )

            self.index = self.pc.Index(self.index_name)
            logger.info(f"Connected to index: {self.index_name}")

        except Exception as e:
            logger.error(f"Error initializing Pinecone: {e}")
            raise

    def add_document(self, document_id: str, chunks: List[str], metadata: Dict) -> int:
        """Add document chunks to vector store"""
        vectors = []

        for i, chunk in enumerate(chunks):
            embedding = self.model.encode(chunk).tolist()

            vectors.append({
                "id": f"{document_id}_chunk_{i}",
                "values": embedding,
                "metadata": {
                    **metadata,
                    "document_id": document_id,
                    "chunk_index": i,
                    "text": chunk
                }
            })

        # Upsert in batches
        batch_size = 100
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            self.index.upsert(vectors=batch)

        logger.info(f"Added {len(vectors)} vectors for document {document_id}")
        return len(vectors)

    def search(self, query: str, top_k: int = 5, document_id: Optional[str] = None) -> List[Dict]:
        """Search for similar chunks"""
        query_embedding = self.model.encode(query).tolist()

        filter_dict = {"document_id": document_id} if document_id else None

        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
            filter=filter_dict
        )

        return [
            {
                "text": match["metadata"]["text"],
                "score": match["score"],
                "metadata": match["metadata"]
            }
            for match in results["matches"]
        ]

    def get_document_text(self, document_id: str) -> List[str]:
        """Retrieve all chunks for a document"""
        results = self.index.query(
            vector=[0] * self.dimension,
            top_k=10000,
            filter={"document_id": document_id},
            include_metadata=True
        )

        chunks = sorted(
            results["matches"],
            key=lambda x: x["metadata"]["chunk_index"]
        )

        return [chunk["metadata"]["text"] for chunk in chunks]

    def delete_document(self, document_id: str):
        """Delete all chunks for a document"""
        self.index.delete(filter={"document_id": document_id})
        logger.info(f"Deleted document: {document_id}")

    def health_check(self) -> bool:
        """Check Pinecone connection"""
        try:
            self.index.describe_index_stats()
            return True
        except:
            return False

    def get_index_stats(self) -> Dict:
        """Get index statistics"""
        return self.index.describe_index_stats()

vector_store = VectorStore()
```

### **app/services/ai_generator.py**
```python
import json
from typing import List, Dict, Optional
from abc import ABC, abstractmethod
from loguru import logger
from app.config import settings
from app.models.schemas import ContentType, LearningLevel

class AIProvider(ABC):
    """Abstract base class for AI providers"""

    @abstractmethod
    def generate_completion(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        pass

class AnthropicProvider(AIProvider):
    """Anthropic Claude provider"""

    def __init__(self):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.anthropic_model

    def generate_completion(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                system=system_prompt or "You are an expert educational content generator.",
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise

class ContentGenerator:
    """Generate study materials using AI"""

    def __init__(self):
        self.provider = AnthropicProvider()

    def generate_content(
        self,
        content_type: ContentType,
        source_text: str,
        learning_level: LearningLevel,
        num_items: int = 10,
        custom_instructions: Optional[str] = None
    ) -> List[Dict]:
        """Generate content based on type"""

        prompts = {
            ContentType.MCQ: self._get_mcq_prompt,
            ContentType.SHORT_ANSWER: self._get_short_answer_prompt,
            ContentType.FLASHCARD: self._get_flashcard_prompt,
            ContentType.STUDY_NOTES: self._get_study_notes_prompt,
            ContentType.SUMMARY: self._get_summary_prompt,
            ContentType.EXAM_QUESTIONS: self._get_exam_questions_prompt,
            ContentType.KEY_CONCEPTS: self._get_key_concepts_prompt
        }

        prompt_func = prompts.get(content_type)
        if not prompt_func:
            raise ValueError(f"Unsupported content type: {content_type}")

        prompt = prompt_func(source_text, learning_level, num_items, custom_instructions)

        response = self.provider.generate_completion(prompt)

        # Parse JSON response
        try:
            content = json.loads(response)
            return content if isinstance(content, list) else [content]
        except:
            return [{"content": response}]

    def _get_mcq_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Generate {num} multiple-choice questions from this text at {level.value} level.

Text: {text[:3000]}

Return JSON array with this format:
[{{"question": "...", "options": ["A", "B", "C", "D"], "correct_answer": "A", "explanation": "..."}}]

{custom or ''}"""

    def _get_flashcard_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Create {num} flashcards from this text at {level.value} level.

Text: {text[:3000]}

Return JSON array: [{{"front": "Question", "back": "Answer"}}]

{custom or ''}"""

    def _get_short_answer_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Generate {num} short answer questions from this text at {level.value} level.

Text: {text[:3000]}

Return JSON array: [{{"question": "...", "sample_answer": "..."}}]

{custom or ''}"""

    def _get_study_notes_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Create structured study notes from this text at {level.value} level with {num} key points.

Text: {text[:3000]}

Return JSON array: [{{"heading": "...", "content": "...", "key_points": ["...", "..."]}}]

{custom or ''}"""

    def _get_summary_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Summarize this text at {level.value} level in {num} key points.

Text: {text[:3000]}

Return JSON: {{"summary": "...", "key_points": ["...", "..."]}}

{custom or ''}"""

    def _get_exam_questions_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Create {num} exam-style questions from this text at {level.value} level.

Text: {text[:3000]}

Return JSON array: [{{"question": "...", "marks": 5, "answer_guidance": "..."}}]

{custom or ''}"""

    def _get_key_concepts_prompt(self, text: str, level: LearningLevel, num: int, custom: Optional[str]) -> str:
        return f"""Extract {num} key concepts from this text at {level.value} level.

Text: {text[:3000]}

Return JSON array: [{{"concept": "...", "definition": "...", "importance": "..."}}]

{custom or ''}"""

content_generator = ContentGenerator()
```

---

## 🎨 Frontend Implementation

### **static/index.html**
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Study Material Generator</title>
    <link rel="stylesheet" href="/static/styles.css">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <!-- Header -->
    <header class="header">
        <div class="container">
            <div class="header-content">
                <h1><i class="fas fa-graduation-cap"></i> Study Material Generator</h1>
                <div class="header-status">
                    <span id="status-indicator" class="status-indicator">
                        <i class="fas fa-circle"></i> <span id="status-text">Ready</span>
                    </span>
                </div>
            </div>
        </div>
    </header>

    <!-- Main Container -->
    <div class="container">
        <!-- Navigation Tabs -->
        <div class="tabs">
            <button class="tab-button active" data-tab="upload">
                <i class="fas fa-upload"></i> Upload Document
            </button>
            <button class="tab-button" data-tab="generate">
                <i class="fas fa-magic"></i> Generate Materials
            </button>
            <button class="tab-button" data-tab="search">
                <i class="fas fa-search"></i> Search
            </button>
            <button class="tab-button" data-tab="documents">
                <i class="fas fa-folder-open"></i> My Documents
            </button>
            <button class="tab-button" data-tab="health">
                <i class="fas fa-heartbeat"></i> Health Check
            </button>
        </div>

        <!-- Tab Contents -->
        <div class="tab-content">
            <!-- Upload Document Tab -->
            <div id="upload" class="tab-pane active">
                <div class="card">
                    <h2><i class="fas fa-file-upload"></i> Upload Your Document</h2>
                    <p class="subtitle">Upload a PDF, DOCX, or TXT file to generate study materials</p>

                    <div class="upload-area" id="uploadArea">
                        <i class="fas fa-cloud-upload-alt"></i>
                        <h3>Drag & Drop your file here</h3>
                        <p>or click to browse</p>
                        <input type="file" id="fileInput" accept=".pdf,.docx,.txt" hidden>
                        <div class="file-types">
                            <span><i class="fas fa-file-pdf"></i> PDF</span>
                            <span><i class="fas fa-file-word"></i> DOCX</span>
                            <span><i class="fas fa-file-alt"></i> TXT</span>
                        </div>
                    </div>

                    <div id="fileInfo" class="file-info" style="display: none;">
                        <div class="file-details">
                            <i class="fas fa-file"></i>
                            <div>
                                <strong id="fileName"></strong>
                                <p id="fileSize"></p>
                            </div>
                        </div>
                        <button class="btn btn-primary" id="uploadBtn">
                            <i class="fas fa-upload"></i> Upload
                        </button>
                    </div>

                    <div id="uploadProgress" class="progress-container" style="display: none;">
                        <div class="progress-bar">
                            <div class="progress-fill"></div>
                        </div>
                        <p class="progress-text">Uploading and processing...</p>
                    </div>

                    <div id="uploadResult" class="result-message" style="display: none;"></div>
                </div>
            </div>

            <!-- Generate Materials Tab -->
            <div id="generate" class="tab-pane">
                <div class="card">
                    <h2><i class="fas fa-magic"></i> Generate Study Materials</h2>
                    <p class="subtitle">Create various types of study materials from your documents</p>

                    <form id="generateForm" class="form">
                        <div class="form-group">
                            <label for="docSelect">Select Document</label>
                            <select id="docSelect" class="form-control" required>
                                <option value="">Choose a document...</option>
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="contentType">Content Type</label>
                            <select id="contentType" class="form-control" required>
                                <option value="mcq">Multiple Choice Questions</option>
                                <option value="short_answer">Short Answer Questions</option>
                                <option value="flashcard">Flashcards</option>
                                <option value="study_notes">Study Notes</option>
                                <option value="summary">Summary</option>
                                <option value="exam_questions">Exam Questions</option>
                                <option value="key_concepts">Key Concepts</option>
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="learningLevel">Learning Level</label>
                            <select id="learningLevel" class="form-control" required>
                                <option value="beginner">Beginner</option>
                                <option value="intermediate" selected>Intermediate</option>
                                <option value="advanced">Advanced</option>
                            </select>
                        </div>

                        <div class="form-group">
                            <label for="numItems">Number of Items</label>
                            <input type="number" id="numItems" class="form-control" value="10" min="1" max="50">
                        </div>

                        <div class="form-group">
                            <label for="customInstructions">Custom Instructions (Optional)</label>
                            <textarea id="customInstructions" class="form-control" rows="3"
                                placeholder="Add any specific requirements..."></textarea>
                        </div>

                        <button type="submit" class="btn btn-primary btn-large">
                            <i class="fas fa-magic"></i> Generate Materials
                        </button>
                    </form>

                    <div id="generateProgress" class="progress-container" style="display: none;">
                        <div class="progress-bar">
                            <div class="progress-fill infinite"></div>
                        </div>
                        <p class="progress-text">Generating content with AI...</p>
                    </div>

                    <div id="generateResult" class="content-display" style="display: none;"></div>
                </div>
            </div>

            <!-- Search Tab -->
            <div id="search" class="tab-pane">
                <div class="card">
                    <h2><i class="fas fa-search"></i> Semantic Search</h2>
                    <p class="subtitle">Search across all your documents using natural language</p>

                    <form id="searchForm" class="form">
                        <div class="form-group">
                            <label for="searchQuery">Enter your question or topic</label>
                            <input type="text" id="searchQuery" class="form-control"
                                placeholder="e.g., What is machine learning?" required>
                        </div>

                        <button type="submit" class="btn btn-primary btn-large">
                            <i class="fas fa-search"></i> Search
                        </button>
                    </form>

                    <div id="searchResult" class="search-results" style="display: none;"></div>
                </div>
            </div>

            <!-- My Documents Tab -->
            <div id="documents" class="tab-pane">
                <div class="card">
                    <h2><i class="fas fa-folder-open"></i> My Documents</h2>
                    <p class="subtitle">Manage your uploaded documents</p>

                    <div id="documentsList" class="documents-grid"></div>
                </div>
            </div>

            <!-- Health Check Tab -->
            <div id="health" class="tab-pane">
                <div class="card">
                    <h2><i class="fas fa-heartbeat"></i> System Health</h2>
                    <p class="subtitle">Check the status of all system components</p>

                    <button id="healthCheckBtn" class="btn btn-primary">
                        <i class="fas fa-sync"></i> Run Health Check
                    </button>

                    <div id="healthResult" class="health-status" style="display: none;"></div>
                </div>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="footer">
        <div class="container">
            <p>&copy; 2025 Study Material Generator | Built with FastAPI & AI</p>
        </div>
    </footer>

    <script src="/static/app.js"></script>
</body>
</html>
```

### **static/styles.css**
```css
:root {
    --primary-color: #6366f1;
    --primary-dark: #4f46e5;
    --secondary-color: #8b5cf6;
    --success-color: #10b981;
    --danger-color: #ef4444;
    --warning-color: #f59e0b;
    --text-primary: #1f2937;
    --text-secondary: #6b7280;
    --bg-color: #f9fafb;
    --border-color: #e5e7eb;
    --gradient-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: var(--bg-color);
    color: var(--text-primary);
    line-height: 1.6;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
}

/* Header */
.header {
    background: var(--gradient-primary);
    color: white;
    padding: 24px 0;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.header h1 {
    font-size: 28px;
    font-weight: 700;
}

.status-indicator {
    display: flex;
    align-items: center;
    gap: 8px;
    background: rgba(255, 255, 255, 0.2);
    padding: 8px 16px;
    border-radius: 20px;
}

.status-indicator.online i {
    color: var(--success-color);
}

.status-indicator.offline i {
    color: var(--danger-color);
}

/* Tabs */
.tabs {
    display: flex;
    gap: 12px;
    margin: 32px 0;
    flex-wrap: wrap;
}

.tab-button {
    background: white;
    border: 2px solid var(--border-color);
    padding: 14px 24px;
    border-radius: 12px;
    cursor: pointer;
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    transition: all 0.3s ease;
    display: flex;
    align-items: center;
    gap: 8px;
}

.tab-button:hover {
    border-color: var(--primary-color);
    background: #f8f9ff;
    transform: translateY(-2px);
}

.tab-button.active {
    background: var(--primary-color);
    color: white;
    border-color: var(--primary-color);
}

/* Tab Content */
.tab-content {
    margin-bottom: 40px;
}

.tab-pane {
    display: none;
}

.tab-pane.active {
    display: block;
    animation: fadeIn 0.4s ease;
}

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Card */
.card {
    background: white;
    border-radius: 16px;
    padding: 32px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.card h2 {
    font-size: 24px;
    margin-bottom: 8px;
    color: var(--text-primary);
}

.subtitle {
    color: var(--text-secondary);
    margin-bottom: 28px;
}

/* Upload Area */
.upload-area {
    border: 3px dashed var(--border-color);
    border-radius: 16px;
    padding: 80px 30px;
    text-align: center;
    cursor: pointer;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    background: linear-gradient(135deg, #f8f9ff 0%, #ffffff 100%);
    position: relative;
    overflow: hidden;
}

.upload-area::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 50% 50%, rgba(79, 70, 229, 0.03), transparent 70%);
    opacity: 0;
    transition: opacity 0.4s ease;
}

.upload-area:hover::before {
    opacity: 1;
}

.upload-area:hover {
    border-color: var(--primary-color);
    background: linear-gradient(135deg, #eef2ff 0%, #f8f9ff 100%);
    transform: translateY(-4px);
    box-shadow: 0 12px 40px rgba(79, 70, 229, 0.15);
}

.upload-area:active {
    transform: translateY(-2px);
}

.upload-area i.fa-cloud-upload-alt {
    font-size: 64px;
    color: var(--primary-color);
    margin-bottom: 24px;
    display: block;
    animation: float 3s ease-in-out infinite;
    position: relative;
    z-index: 0;
    pointer-events: none;
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-10px); }
}

.upload-area h3 {
    font-size: 24px;
    margin-bottom: 12px;
    font-weight: 600;
    color: var(--text-primary);
    position: relative;
    z-index: 0;
    pointer-events: none;
}

.upload-area p {
    color: var(--text-secondary);
    margin-bottom: 24px;
    font-size: 16px;
    position: relative;
    z-index: 0;
    pointer-events: none;
}

#fileInput {
    position: absolute;
    opacity: 0;
    pointer-events: none;
    width: 0;
    height: 0;
}

.file-types {
    display: flex;
    gap: 16px;
    justify-content: center;
    margin-top: 28px;
    position: relative;
    z-index: 1;
    pointer-events: none;
}

.file-types span {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 10px 18px;
    background: white;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 500;
    color: var(--text-primary);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    transition: all 0.3s ease;
    pointer-events: none;
}

.file-types span:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2);
}

.file-types span i {
    font-size: 18px;
    color: var(--primary-color);
    pointer-events: none;
}

/* Form */
.form {
    margin-top: 28px;
}

.form-group {
    margin-bottom: 24px;
}

.form-group label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600;
    color: var(--text-primary);
}

.form-control {
    width: 100%;
    padding: 12px 16px;
    border: 2px solid var(--border-color);
    border-radius: 10px;
    font-size: 15px;
    transition: all 0.3s ease;
    font-family: inherit;
}

.form-control:focus {
    outline: none;
    border-color: var(--primary-color);
    box-shadow: 0 0 0 4px rgba(99, 102, 241, 0.1);
}

/* Buttons */
.btn {
    padding: 12px 24px;
    border: none;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    gap: 8px;
}

.btn-primary {
    background: var(--primary-color);
    color: white;
}

.btn-primary:hover {
    background: var(--primary-dark);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.3);
}

.btn-large {
    padding: 16px 32px;
    font-size: 16px;
    width: 100%;
    justify-content: center;
}

/* Progress */
.progress-container {
    margin: 24px 0;
}

.progress-bar {
    height: 8px;
    background: var(--bg-color);
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 12px;
}

.progress-fill {
    height: 100%;
    background: var(--gradient-primary);
    border-radius: 10px;
    transition: width 0.3s ease;
}

.progress-fill.infinite {
    width: 40%;
    animation: loading 1.5s infinite;
}

@keyframes loading {
    0% { margin-left: 0%; }
    50% { margin-left: 60%; }
    100% { margin-left: 0%; }
}

.progress-text {
    text-align: center;
    color: var(--text-secondary);
    font-size: 14px;
}

/* Results */
.result-message {
    padding: 16px;
    border-radius: 10px;
    margin-top: 24px;
}

.result-message.success {
    background: #d1fae5;
    color: #065f46;
    border: 1px solid #10b981;
}

.result-message.error {
    background: #fee2e2;
    color: #991b1b;
    border: 1px solid #ef4444;
}

/* Content Display */
.content-display {
    margin-top: 28px;
    max-height: 600px;
    overflow-y: auto;
}

.content-item {
    background: var(--bg-color);
    padding: 20px;
    border-radius: 12px;
    margin-bottom: 16px;
    border-left: 4px solid var(--primary-color);
}

/* Documents Grid */
.documents-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
    margin-top: 24px;
}

.document-card {
    background: var(--bg-color);
    padding: 20px;
    border-radius: 12px;
    border: 2px solid var(--border-color);
    transition: all 0.3s ease;
}

.document-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    border-color: var(--primary-color);
}

/* Footer */
.footer {
    background: var(--text-primary);
    color: white;
    text-align: center;
    padding: 24px 0;
    margin-top: 60px;
}

/* Responsive */
@media (max-width: 768px) {
    .header-content {
        flex-direction: column;
        gap: 16px;
    }

    .tabs {
        flex-direction: column;
    }

    .tab-button {
        width: 100%;
        justify-content: center;
    }
}
```

### **static/app.js**
```javascript
// Configuration
const API_BASE_URL = 'http://localhost:8000';

// State
let selectedFile = null;
let documents = [];

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    initializeUpload();
    initializeGenerate();
    initializeSearch();
    initializeDocuments();
    initializeHealth();
    checkApiHealth();
});

// Tab Management
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-button');
    const tabPanes = document.querySelectorAll('.tab-pane');

    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;

            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabPanes.forEach(pane => pane.classList.remove('active'));

            button.classList.add('active');
            document.getElementById(tabName).classList.add('active');

            if (tabName === 'documents') {
                loadDocuments();
            } else if (tabName === 'generate' || tabName === 'search') {
                loadDocumentsForDropdown();
            }
        });
    });
}

// Health Check
async function checkApiHealth() {
    const statusIndicator = document.getElementById('status-indicator');
    const statusText = document.getElementById('status-text');

    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (data.status === 'healthy') {
            statusIndicator.classList.add('online');
            statusText.textContent = 'Online';
        } else {
            statusIndicator.classList.remove('online');
            statusIndicator.classList.add('offline');
            statusText.textContent = 'Degraded';
        }
    } catch (error) {
        statusIndicator.classList.remove('online');
        statusIndicator.classList.add('offline');
        statusText.textContent = 'Offline';
    }
}

// Upload Functionality
function initializeUpload() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const uploadBtn = document.getElementById('uploadBtn');

    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--primary-color)';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = 'var(--border-color)';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = 'var(--border-color)';

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    uploadBtn.addEventListener('click', uploadFile);
}

function handleFileSelect(file) {
    selectedFile = file;

    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = `${(file.size / 1024).toFixed(2)} KB`;
    document.getElementById('fileInfo').style.display = 'flex';
    document.getElementById('uploadResult').style.display = 'none';
}

async function uploadFile() {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append('file', selectedFile);

    const progressContainer = document.getElementById('uploadProgress');
    const resultDiv = document.getElementById('uploadResult');

    progressContainer.style.display = 'block';
    resultDiv.style.display = 'none';

    try {
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        progressContainer.style.display = 'none';

        if (response.ok) {
            resultDiv.className = 'result-message success';
            resultDiv.innerHTML = `
                <i class="fas fa-check-circle"></i>
                <strong>Success!</strong> Document uploaded and processed.
                <br><small>Document ID: ${data.document_id} | Chunks: ${data.chunks_created}</small>
            `;
        } else {
            throw new Error(data.detail || 'Upload failed');
        }

        resultDiv.style.display = 'block';
        selectedFile = null;
        document.getElementById('fileInfo').style.display = 'none';

    } catch (error) {
        progressContainer.style.display = 'none';
        resultDiv.className = 'result-message error';
        resultDiv.innerHTML = `<i class="fas fa-exclamation-circle"></i> Error: ${error.message}`;
        resultDiv.style.display = 'block';
    }
}

// Generate Materials
function initializeGenerate() {
    const form = document.getElementById('generateForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const data = {
            document_id: document.getElementById('docSelect').value,
            content_type: document.getElementById('contentType').value,
            learning_level: document.getElementById('learningLevel').value,
            num_items: parseInt(document.getElementById('numItems').value),
            custom_instructions: document.getElementById('customInstructions').value || null
        };

        const progressContainer = document.getElementById('generateProgress');
        const resultDiv = document.getElementById('generateResult');

        progressContainer.style.display = 'block';
        resultDiv.style.display = 'none';

        try {
            const response = await fetch(`${API_BASE_URL}/generate`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            const result = await response.json();

            progressContainer.style.display = 'none';

            if (response.ok) {
                displayGeneratedContent(result);
            } else {
                throw new Error(result.detail || 'Generation failed');
            }

        } catch (error) {
            progressContainer.style.display = 'none';
            resultDiv.innerHTML = `<div class="result-message error">
                <i class="fas fa-exclamation-circle"></i> Error: ${error.message}
            </div>`;
            resultDiv.style.display = 'block';
        }
    });
}

function displayGeneratedContent(result) {
    const resultDiv = document.getElementById('generateResult');
    let html = `<h3>Generated ${result.content_type} (${result.learning_level})</h3>`;

    result.content.forEach((item, index) => {
        html += `<div class="content-item">
            <h4>Item ${index + 1}</h4>
            <pre>${JSON.stringify(item, null, 2)}</pre>
        </div>`;
    });

    resultDiv.innerHTML = html;
    resultDiv.style.display = 'block';
}

// Search
function initializeSearch() {
    const form = document.getElementById('searchForm');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        const query = document.getElementById('searchQuery').value;

        try {
            const response = await fetch(`${API_BASE_URL}/search`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({query, top_k: 5})
            });

            const data = await response.json();
            displaySearchResults(data);

        } catch (error) {
            alert(`Search error: ${error.message}`);
        }
    });
}

function displaySearchResults(data) {
    const resultDiv = document.getElementById('searchResult');

    if (data.results.length === 0) {
        resultDiv.innerHTML = '<p>No results found.</p>';
    } else {
        let html = '<h3>Search Results</h3>';
        data.results.forEach((result, index) => {
            html += `<div class="content-item">
                <h4>Result ${index + 1} (Score: ${result.score.toFixed(3)})</h4>
                <p>${result.text}</p>
                <small>Document: ${result.document_id}</small>
            </div>`;
        });
        resultDiv.innerHTML = html;
    }

    resultDiv.style.display = 'block';
}

// Documents
function initializeDocuments() {
    // Initialized when tab is clicked
}

async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();

        const grid = document.getElementById('documentsList');

        if (data.documents.length === 0) {
            grid.innerHTML = '<p>No documents uploaded yet.</p>';
        } else {
            grid.innerHTML = data.documents.map(doc => `
                <div class="document-card">
                    <h4><i class="fas fa-file"></i> ${doc.filename}</h4>
                    <p><small>Uploaded: ${new Date(doc.upload_date).toLocaleDateString()}</small></p>
                    <p><small>Chunks: ${doc.chunks} | Size: ${(doc.file_size / 1024).toFixed(2)} KB</small></p>
                    <button class="btn btn-primary" onclick="deleteDocument('${doc.document_id}')">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

async function loadDocumentsForDropdown() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);
        const data = await response.json();

        const select = document.getElementById('docSelect');
        select.innerHTML = '<option value="">Choose a document...</option>';

        data.documents.forEach(doc => {
            const option = document.createElement('option');
            option.value = doc.document_id;
            option.textContent = doc.filename;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading documents:', error);
    }
}

async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document?')) return;

    try {
        const response = await fetch(`${API_BASE_URL}/documents/${docId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadDocuments();
        } else {
            alert('Error deleting document');
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Health Check
function initializeHealth() {
    const btn = document.getElementById('healthCheckBtn');
    btn.addEventListener('click', performHealthCheck);
}

async function performHealthCheck() {
    const resultDiv = document.getElementById('healthResult');

    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        resultDiv.innerHTML = `
            <div class="content-item">
                <h3>System Status: ${data.status.toUpperCase()}</h3>
                <p><i class="fas fa-database"></i> Pinecone: ${data.pinecone ? '✅ Connected' : '❌ Disconnected'}</p>
                <p><i class="fas fa-brain"></i> AI Provider: ${data.ai_provider ? '✅ Active' : '❌ Inactive'}</p>
            </div>
        `;
        resultDiv.style.display = 'block';

    } catch (error) {
        resultDiv.innerHTML = `<div class="result-message error">
            <i class="fas fa-exclamation-circle"></i> Cannot connect to API
        </div>`;
        resultDiv.style.display = 'block';
    }
}
```

---

## 🚀 Utility Files

### **start.bat** (Windows)
```batch
@echo off
echo Starting Study Material Generator...
cd /d "%~dp0"
call app\.venv\Scripts\activate.bat
python -m app.main
pause
```

### **check_setup.py**
```python
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

def check_setup():
    checks = {
        "✅ .env file exists": Path(".env").exists(),
        "✅ ANTHROPIC_API_KEY set": bool(os.getenv("ANTHROPIC_API_KEY")),
        "✅ PINECONE_API_KEY set": bool(os.getenv("PINECONE_API_KEY")),
        "✅ static folder exists": Path("static").exists(),
        "✅ uploads folder exists": Path("uploads").exists() or Path("uploads").mkdir(exist_ok=True),
        "✅ logs folder exists": Path("logs").exists() or Path("logs").mkdir(exist_ok=True)
    }

    print("\\n=== Setup Check ===\\n")
    for check, passed in checks.items():
        print(f"{check if passed else check.replace('✅', '❌')}")

    print("\\n=== Configuration ===")
    print(f"AI Provider: {os.getenv('AI_PROVIDER', 'anthropic')}")
    print(f"Anthropic Model: {os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20240620')}")
    print(f"Pinecone Index: {os.getenv('PINECONE_INDEX_NAME', 'study-materials')}")

    all_passed = all(checks.values())
    print(f"\\n{'✅ All checks passed!' if all_passed else '❌ Some checks failed'}")

    return all_passed

if __name__ == "__main__":
    check_setup()
```

### **test_endpoints.py**
```python
import requests
import json

API_BASE_URL = "http://localhost:8000"

def test_health():
    print("\\n=== Testing Health Check ===")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")

def test_upload():
    print("\\n=== Testing Document Upload ===")
    # Create test file
    with open("test_document.txt", "w") as f:
        f.write("Machine learning is a subset of artificial intelligence.")

    with open("test_document.txt", "rb") as f:
        files = {"file": ("test_document.txt", f, "text/plain")}
        response = requests.post(f"{API_BASE_URL}/upload", files=files)

    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    return data.get("document_id")

def test_generate(doc_id):
    print("\\n=== Testing Content Generation ===")
    payload = {
        "document_id": doc_id,
        "content_type": "mcq",
        "learning_level": "intermediate",
        "num_items": 3
    }
    response = requests.post(f"{API_BASE_URL}/generate", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)[:500]}...")

def test_search():
    print("\\n=== Testing Search ===")
    payload = {"query": "What is machine learning?", "top_k": 3}
    response = requests.post(f"{API_BASE_URL}/search", json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)[:500]}...")

if __name__ == "__main__":
    print("🧪 Testing Study Material Generator API")
    test_health()
    doc_id = test_upload()
    if doc_id:
        test_generate(doc_id)
        test_search()
    print("\\n✅ All tests completed!")
```

---

## 📝 Setup Instructions

### 1. Create Project Structure
```bash
mkdir study-material-generator
cd study-material-generator
mkdir -p app/models app/services static uploads logs
```

### 2. Install Dependencies
```bash
python -m venv app/.venv
source app/.venv/bin/activate  # On Windows: app\.venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Run Application
```bash
python -m app.main
# Or use: start.bat (Windows)
```

### 5. Access Frontend
Open browser: **http://localhost:8000**

---

## ✅ Key Features Summary

1. **Document Processing**: PDF, DOCX, TXT with text extraction and chunking
2. **Vector Storage**: Pinecone serverless with 384-dim embeddings
3. **AI Generation**: 7 content types × 3 learning levels = 21 combinations
4. **Semantic Search**: Natural language queries with relevance scoring
5. **Document Management**: Upload, list, delete with metadata tracking
6. **Modern Frontend**: Responsive UI with animations and real-time updates
7. **Health Monitoring**: System status and component checks
8. **Error Handling**: Comprehensive validation and error messages

---

## 🔑 Critical Configuration Notes

1. **Anthropic Model**: Must use `claude-3-5-sonnet-20240620` (latest available)
2. **Pinecone Environment**: Leave EMPTY for serverless (new accounts)
3. **Package Versions**: All use `>=` for future compatibility
4. **Static Files**: Mounted at `/static/`, referenced as `/static/styles.css` and `/static/app.js`
5. **File Input**: Uses `pointer-events: none` on child elements to ensure clicks work
6. **CORS**: Enabled for all origins (restrict in production)

---

## 🎯 Testing Checklist

- [ ] Server starts without errors
- [ ] Frontend loads at http://localhost:8000
- [ ] Health check shows "Online"
- [ ] Can upload PDF/DOCX/TXT files
- [ ] Documents appear in "My Documents"
- [ ] Can generate all 7 content types
- [ ] Search returns relevant results
- [ ] Can delete documents
- [ ] All API endpoints respond correctly

---

**This prompt contains everything needed to recreate the complete Study Material Generator application with identical functionality and modern design.**
