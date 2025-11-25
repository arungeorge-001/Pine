"""
Document processing service for extracting text from various file formats
"""
import io
import re
from typing import List, Dict, Tuple
from pathlib import Path
import PyPDF2
import pdfplumber
from docx import Document
from loguru import logger


class DocumentProcessor:
    """Handles document parsing and text extraction"""

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def process_file(self, file_content: bytes, filename: str) -> Tuple[str, Dict]:
        """
        Process uploaded file and extract text

        Args:
            file_content: Raw file bytes
            filename: Original filename

        Returns:
            Tuple of (extracted_text, metadata)
        """
        file_extension = Path(filename).suffix.lower()

        processors = {
            '.pdf': self._process_pdf,
            '.docx': self._process_docx,
            '.txt': self._process_txt,
        }

        processor = processors.get(file_extension)
        if not processor:
            raise ValueError(f"Unsupported file type: {file_extension}")

        logger.info(f"Processing {filename} ({file_extension})")
        return processor(file_content, filename)

    def _process_pdf(self, content: bytes, filename: str) -> Tuple[str, Dict]:
        """Extract text from PDF using pdfplumber for better accuracy"""
        text_parts = []
        metadata = {"filename": filename, "pages": 0, "file_type": "pdf"}

        try:
            with pdfplumber.open(io.BytesIO(content)) as pdf:
                metadata["pages"] = len(pdf.pages)

                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        # Clean and format text
                        cleaned_text = self._clean_text(page_text)
                        text_parts.append(f"--- Page {page_num} ---\n{cleaned_text}")

                full_text = "\n\n".join(text_parts)
                logger.info(f"Extracted {len(full_text)} characters from {metadata['pages']} pages")

        except Exception as e:
            logger.error(f"pdfplumber failed, trying PyPDF2: {e}")
            # Fallback to PyPDF2
            full_text = self._process_pdf_fallback(content, metadata)

        return full_text, metadata

    def _process_pdf_fallback(self, content: bytes, metadata: Dict) -> str:
        """Fallback PDF processor using PyPDF2"""
        text_parts = []
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
        metadata["pages"] = len(pdf_reader.pages)

        for page_num, page in enumerate(pdf_reader.pages, 1):
            text = page.extract_text()
            if text:
                cleaned_text = self._clean_text(text)
                text_parts.append(f"--- Page {page_num} ---\n{cleaned_text}")

        return "\n\n".join(text_parts)

    def _process_docx(self, content: bytes, filename: str) -> Tuple[str, Dict]:
        """Extract text from DOCX file"""
        doc = Document(io.BytesIO(content))
        text_parts = []

        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells)
                if row_text.strip():
                    text_parts.append(row_text)

        full_text = "\n\n".join(text_parts)
        cleaned_text = self._clean_text(full_text)

        metadata = {
            "filename": filename,
            "paragraphs": len(doc.paragraphs),
            "tables": len(doc.tables),
            "file_type": "docx"
        }

        logger.info(f"Extracted {len(cleaned_text)} characters from DOCX")
        return cleaned_text, metadata

    def _process_txt(self, content: bytes, filename: str) -> Tuple[str, Dict]:
        """Extract text from TXT file"""
        # Try different encodings
        for encoding in ['utf-8', 'latin-1', 'cp1252']:
            try:
                text = content.decode(encoding)
                cleaned_text = self._clean_text(text)

                metadata = {
                    "filename": filename,
                    "encoding": encoding,
                    "file_type": "txt"
                }

                logger.info(f"Extracted {len(cleaned_text)} characters from TXT")
                return cleaned_text, metadata
            except UnicodeDecodeError:
                continue

        raise ValueError("Unable to decode text file with supported encodings")

    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,;:!?()\-\'\"]+', '', text)
        # Normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()

    def chunk_text(self, text: str, metadata: Dict) -> List[Dict]:
        """
        Split text into overlapping chunks for better context preservation

        Args:
            text: Full document text
            metadata: Document metadata

        Returns:
            List of chunk dictionaries with text and metadata
        """
        chunks = []

        # Split by sentences for better semantic coherence
        sentences = re.split(r'(?<=[.!?])\s+', text)

        current_chunk = []
        current_length = 0
        chunk_id = 0

        for sentence in sentences:
            sentence_length = len(sentence)

            if current_length + sentence_length > self.chunk_size and current_chunk:
                # Create chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    "text": chunk_text,
                    "chunk_id": chunk_id,
                    "metadata": {
                        **metadata,
                        "chunk_index": chunk_id,
                        "chunk_length": len(chunk_text)
                    }
                })
                chunk_id += 1

                # Keep overlap
                overlap_text = ' '.join(current_chunk)
                if len(overlap_text) > self.chunk_overlap:
                    # Find sentences to keep for overlap
                    overlap_sentences = []
                    overlap_length = 0
                    for s in reversed(current_chunk):
                        if overlap_length + len(s) <= self.chunk_overlap:
                            overlap_sentences.insert(0, s)
                            overlap_length += len(s)
                        else:
                            break
                    current_chunk = overlap_sentences
                    current_length = overlap_length
                else:
                    current_chunk = []
                    current_length = 0

            current_chunk.append(sentence)
            current_length += sentence_length

        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                "text": chunk_text,
                "chunk_id": chunk_id,
                "metadata": {
                    **metadata,
                    "chunk_index": chunk_id,
                    "chunk_length": len(chunk_text)
                }
            })

        logger.info(f"Created {len(chunks)} chunks from document")
        return chunks

    def extract_topics(self, text: str) -> List[str]:
        """
        Extract potential topics from text using simple heuristics
        Can be enhanced with NLP libraries
        """
        # Extract capitalized phrases (potential topics/concepts)
        topics = set()

        # Find capitalized words that aren't at sentence start
        words = text.split()
        for i, word in enumerate(words):
            if word[0].isupper() and i > 0 and words[i-1][-1] not in '.!?':
                topics.add(word)

        # Find quoted terms (often key concepts)
        quoted = re.findall(r'"([^"]+)"', text)
        topics.update(quoted)

        # Find bold/emphasized terms (in markdown-style)
        emphasized = re.findall(r'\*\*([^*]+)\*\*', text)
        topics.update(emphasized)

        return sorted(list(topics))[:20]  # Limit to top 20
