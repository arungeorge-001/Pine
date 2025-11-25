"""
Main FastAPI application for Study Material Generator
"""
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
from app.models.schemas import (
    DocumentUploadResponse,
    GenerateContentRequest,
    GeneratedContent,
    SearchRequest,
    SearchResponse,
    SearchResult,
    HealthResponse,
    DocumentInfo
)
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

# In-memory storage for document metadata (use database in production)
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
        "docs": "/docs",
        "frontend": "Not available"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    pinecone_status = vector_store.health_check()

    return HealthResponse(
        status="healthy" if pinecone_status else "degraded",
        pinecone_connected=pinecone_status,
        ai_provider=settings.ai_provider
    )


@app.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Documents"]
)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document (PDF, DOCX, TXT) for processing

    - **file**: Document file to upload
    - Returns document ID and processing information
    """
    try:
        # Validate file type
        allowed_extensions = ['.pdf', '.docx', '.txt']
        file_extension = file.filename.split('.')[-1].lower()

        if f'.{file_extension}' not in allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )

        # Check file size
        content = await file.read()
        file_size_mb = len(content) / (1024 * 1024)

        if file_size_mb > settings.max_file_size_mb:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File too large. Max size: {settings.max_file_size_mb}MB"
            )

        logger.info(f"Processing upload: {file.filename} ({file_size_mb:.2f}MB)")

        # Process document
        text, metadata = document_processor.process_file(content, file.filename)

        if not text or len(text.strip()) < 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document appears to be empty or too short"
            )

        # Create chunks
        chunks = document_processor.chunk_text(text, metadata)

        # Generate unique document ID
        document_id = str(uuid.uuid4())

        # Store chunks in Pinecone
        num_vectors = vector_store.upsert_document_chunks(document_id, chunks)

        # Store document metadata
        documents_db[document_id] = {
            "filename": file.filename,
            "file_size": len(content),
            "pages": metadata.get("pages"),
            "chunks_count": len(chunks),
            "upload_date": datetime.utcnow(),
            "status": "ready",
            "metadata": metadata
        }

        logger.info(f"Successfully processed document {document_id}")

        return DocumentUploadResponse(
            document_id=document_id,
            filename=file.filename,
            file_size=len(content),
            pages=metadata.get("pages"),
            chunks_created=num_vectors,
            message="Document uploaded and processed successfully"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        )


@app.post(
    "/generate",
    response_model=GeneratedContent,
    tags=["Content Generation"]
)
async def generate_content(request: GenerateContentRequest):
    """
    Generate study materials from uploaded document

    - **document_id**: ID of uploaded document
    - **content_type**: Type of content to generate (mcq, flashcards, etc.)
    - **learning_level**: Target difficulty level
    - **num_items**: Number of items to generate
    """
    try:
        # Verify document exists
        if request.document_id not in documents_db:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )

        logger.info(
            f"Generating {request.content_type.value} content for document {request.document_id}"
        )

        # Get relevant chunks from vector store
        if request.topic_filter:
            # Search for specific topic
            search_results = vector_store.search(
                query=request.topic_filter,
                document_id=request.document_id,
                top_k=10
            )
        else:
            # Get random chunks (use a generic query)
            search_results = vector_store.get_document_chunks(
                document_id=request.document_id,
                limit=10
            )

        if not search_results:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No content found for this document"
            )

        # Combine chunk texts
        source_text = "\n\n".join([result["text"] for result in search_results[:5]])

        # Generate content using AI
        generated_items = content_generator.generate_content(
            content_type=request.content_type,
            source_text=source_text,
            learning_level=request.learning_level,
            num_items=request.num_items,
            custom_instructions=request.custom_instructions
        )

        logger.info(f"Generated {len(generated_items)} items")

        return GeneratedContent(
            document_id=request.document_id,
            content_type=request.content_type,
            learning_level=request.learning_level,
            items=generated_items,
            total_items=len(generated_items),
            metadata={
                "chunks_used": len(search_results),
                "topic_filter": request.topic_filter
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating content: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating content: {str(e)}"
        )


@app.post(
    "/search",
    response_model=SearchResponse,
    tags=["Search"]
)
async def search_content(request: SearchRequest):
    """
    Semantic search across document content

    - **query**: Search query
    - **document_id**: Optional document ID to filter results
    - **top_k**: Number of results to return
    """
    try:
        logger.info(f"Searching: {request.query}")

        # Perform semantic search
        results = vector_store.search(
            query=request.query,
            document_id=request.document_id,
            top_k=request.top_k
        )

        # Format results
        search_results = [
            SearchResult(
                content=result["text"],
                score=result["score"],
                metadata=result["metadata"],
                chunk_id=result["chunk_id"]
            )
            for result in results
        ]

        return SearchResponse(
            query=request.query,
            results=search_results,
            total_results=len(search_results)
        )

    except Exception as e:
        logger.error(f"Error during search: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Search error: {str(e)}"
        )


@app.get(
    "/documents",
    response_model=List[DocumentInfo],
    tags=["Documents"]
)
async def list_documents():
    """List all uploaded documents"""
    try:
        documents = [
            DocumentInfo(
                document_id=doc_id,
                filename=doc_data["filename"],
                file_size=doc_data["file_size"],
                pages=doc_data.get("pages"),
                chunks_count=doc_data["chunks_count"],
                upload_date=doc_data["upload_date"],
                status=doc_data["status"]
            )
            for doc_id, doc_data in documents_db.items()
        ]

        return documents

    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error listing documents: {str(e)}"
        )


@app.get(
    "/documents/{document_id}",
    response_model=DocumentInfo,
    tags=["Documents"]
)
async def get_document(document_id: str):
    """Get information about a specific document"""
    if document_id not in documents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    doc_data = documents_db[document_id]

    return DocumentInfo(
        document_id=document_id,
        filename=doc_data["filename"],
        file_size=doc_data["file_size"],
        pages=doc_data.get("pages"),
        chunks_count=doc_data["chunks_count"],
        upload_date=doc_data["upload_date"],
        status=doc_data["status"]
    )


@app.delete(
    "/documents/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Documents"]
)
async def delete_document(document_id: str):
    """Delete a document and its vectors"""
    if document_id not in documents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    try:
        # Delete from vector store
        vector_store.delete_document(document_id)

        # Delete from metadata store
        del documents_db[document_id]

        logger.info(f"Deleted document {document_id}")

    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting document: {str(e)}"
        )


@app.get(
    "/stats",
    tags=["Admin"]
)
async def get_stats():
    """Get system statistics"""
    try:
        vector_stats = vector_store.get_stats()

        return {
            "documents_count": len(documents_db),
            "vector_store": vector_stats,
            "ai_provider": settings.ai_provider
        }

    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting stats: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )
