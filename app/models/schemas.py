"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime
from enum import Enum


class LearningLevel(str, Enum):
    """Learning difficulty levels"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class ContentType(str, Enum):
    """Types of study materials to generate"""
    MCQ = "mcq"
    SHORT_ANSWER = "short_answer"
    FLASHCARDS = "flashcards"
    SUMMARY = "summary"
    NOTES = "notes"
    EXAM_QUESTIONS = "exam_questions"
    KEY_CONCEPTS = "key_concepts"


class DocumentUploadResponse(BaseModel):
    """Response after document upload"""
    document_id: str
    filename: str
    file_size: int
    pages: Optional[int] = None
    chunks_created: int
    message: str
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)


class GenerateContentRequest(BaseModel):
    """Request to generate study materials"""
    document_id: str
    content_type: ContentType
    learning_level: LearningLevel = LearningLevel.INTERMEDIATE
    num_items: int = Field(default=10, ge=1, le=50, description="Number of questions/items to generate")
    topic_filter: Optional[str] = Field(default=None, description="Filter by specific topic")
    custom_instructions: Optional[str] = Field(default=None, description="Additional instructions for generation")


class MCQOption(BaseModel):
    """Multiple choice question option"""
    option: str
    text: str


class MCQuestion(BaseModel):
    """Multiple choice question"""
    question: str
    options: List[MCQOption]
    correct_answer: str
    explanation: str
    difficulty: LearningLevel
    topic: Optional[str] = None


class ShortAnswerQuestion(BaseModel):
    """Short answer question"""
    question: str
    sample_answer: str
    key_points: List[str]
    difficulty: LearningLevel
    topic: Optional[str] = None


class Flashcard(BaseModel):
    """Flashcard with front and back"""
    front: str
    back: str
    topic: Optional[str] = None


class KeyConcept(BaseModel):
    """Key concept with explanation"""
    concept: str
    definition: str
    importance: str
    examples: List[str]
    related_concepts: List[str]


class StudyNotes(BaseModel):
    """Structured study notes"""
    title: str
    main_points: List[str]
    detailed_explanation: str
    examples: List[str]
    summary: str


class GeneratedContent(BaseModel):
    """Response containing generated study materials"""
    document_id: str
    content_type: ContentType
    learning_level: LearningLevel
    items: List[dict]  # Will contain MCQuestion, ShortAnswerQuestion, etc.
    total_items: int
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[dict] = None


class SearchRequest(BaseModel):
    """Request to search for relevant content"""
    query: str
    document_id: Optional[str] = None
    top_k: int = Field(default=5, ge=1, le=20)
    learning_level: Optional[LearningLevel] = None


class SearchResult(BaseModel):
    """Search result item"""
    content: str
    score: float
    metadata: dict
    chunk_id: str


class SearchResponse(BaseModel):
    """Response from semantic search"""
    query: str
    results: List[SearchResult]
    total_results: int


class DocumentInfo(BaseModel):
    """Information about uploaded document"""
    document_id: str
    filename: str
    file_size: int
    pages: Optional[int] = None
    chunks_count: int
    upload_date: datetime
    status: str


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    pinecone_connected: bool
    ai_provider: str
