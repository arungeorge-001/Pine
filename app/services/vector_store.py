"""
Vector storage service using Pinecone for semantic search
"""
from typing import List, Dict, Optional
import uuid
from datetime import datetime
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer
from loguru import logger

from app.config import settings


class VectorStore:
    """Handles vector embeddings and storage in Pinecone"""

    def __init__(self):
        self.pc = None
        self.index = None
        self.embedding_model = None
        self._initialize()

    def _initialize(self):
        """Initialize Pinecone connection and embedding model"""
        try:
            # Initialize Pinecone
            self.pc = Pinecone(api_key=settings.pinecone_api_key)

            # Create or connect to index
            index_name = settings.pinecone_index_name

            # Check if index exists
            existing_indexes = self.pc.list_indexes()
            index_exists = any(idx.name == index_name for idx in existing_indexes)

            if not index_exists:
                logger.info(f"Creating new Pinecone index: {index_name}")
                self.pc.create_index(
                    name=index_name,
                    dimension=settings.pinecone_dimension,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )

            # Connect to index
            self.index = self.pc.Index(index_name)
            logger.info(f"Connected to Pinecone index: {index_name}")

            # Load embedding model (using sentence-transformers)
            logger.info("Loading embedding model...")
            self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("Embedding model loaded successfully")

        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            raise

    def health_check(self) -> bool:
        """Check if Pinecone connection is healthy"""
        try:
            if self.index:
                stats = self.index.describe_index_stats()
                logger.debug(f"Pinecone stats: {stats}")
                return True
            return False
        except Exception as e:
            logger.error(f"Pinecone health check failed: {e}")
            return False

    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for text chunks

        Args:
            texts: List of text strings

        Returns:
            List of embedding vectors
        """
        try:
            embeddings = self.embedding_model.encode(
                texts,
                show_progress_bar=False,
                convert_to_numpy=True
            )
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error creating embeddings: {e}")
            raise

    def upsert_document_chunks(
        self,
        document_id: str,
        chunks: List[Dict],
        batch_size: int = 100
    ) -> int:
        """
        Store document chunks in Pinecone with embeddings

        Args:
            document_id: Unique document identifier
            chunks: List of chunk dictionaries with text and metadata
            batch_size: Number of vectors to upsert at once

        Returns:
            Number of vectors upserted
        """
        try:
            vectors_to_upsert = []

            for chunk in chunks:
                # Generate embedding
                embedding = self.create_embeddings([chunk["text"]])[0]

                # Create unique vector ID
                vector_id = f"{document_id}_chunk_{chunk['chunk_id']}"

                # Prepare metadata
                metadata = {
                    **chunk["metadata"],
                    "document_id": document_id,
                    "text": chunk["text"][:1000],  # Truncate for metadata storage
                    "full_text_length": len(chunk["text"]),
                    "timestamp": datetime.utcnow().isoformat()
                }

                vectors_to_upsert.append({
                    "id": vector_id,
                    "values": embedding,
                    "metadata": metadata
                })

                # Upsert in batches
                if len(vectors_to_upsert) >= batch_size:
                    self.index.upsert(vectors=vectors_to_upsert)
                    logger.info(f"Upserted batch of {len(vectors_to_upsert)} vectors")
                    vectors_to_upsert = []

            # Upsert remaining vectors
            if vectors_to_upsert:
                self.index.upsert(vectors=vectors_to_upsert)
                logger.info(f"Upserted final batch of {len(vectors_to_upsert)} vectors")

            total_upserted = len(chunks)
            logger.info(f"Successfully stored {total_upserted} chunks for document {document_id}")
            return total_upserted

        except Exception as e:
            logger.error(f"Error upserting document chunks: {e}")
            raise

    def search(
        self,
        query: str,
        document_id: Optional[str] = None,
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Semantic search for relevant chunks

        Args:
            query: Search query
            document_id: Optional document ID to filter results
            top_k: Number of results to return
            filter_metadata: Additional metadata filters

        Returns:
            List of search results with text and metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.create_embeddings([query])[0]

            # Build filter
            filter_dict = {}
            if document_id:
                filter_dict["document_id"] = document_id
            if filter_metadata:
                filter_dict.update(filter_metadata)

            # Query Pinecone
            search_params = {
                "vector": query_embedding,
                "top_k": top_k,
                "include_metadata": True
            }

            if filter_dict:
                search_params["filter"] = filter_dict

            results = self.index.query(**search_params)

            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "chunk_id": match.id,
                    "score": float(match.score),
                    "text": match.metadata.get("text", ""),
                    "metadata": {
                        k: v for k, v in match.metadata.items()
                        if k not in ["text"]  # Exclude text from metadata dict
                    }
                })

            logger.info(f"Found {len(formatted_results)} results for query: {query[:50]}...")
            return formatted_results

        except Exception as e:
            logger.error(f"Error during search: {e}")
            raise

    def get_document_chunks(self, document_id: str, limit: int = 100) -> List[Dict]:
        """
        Retrieve all chunks for a specific document

        Args:
            document_id: Document identifier
            limit: Maximum number of chunks to retrieve

        Returns:
            List of document chunks
        """
        try:
            # Use a dummy query to get all chunks with filtering
            results = self.search(
                query="",
                document_id=document_id,
                top_k=limit
            )
            return results
        except Exception as e:
            logger.error(f"Error retrieving document chunks: {e}")
            raise

    def delete_document(self, document_id: str) -> bool:
        """
        Delete all vectors associated with a document

        Args:
            document_id: Document identifier

        Returns:
            Success status
        """
        try:
            # Delete by filter (requires metadata filtering)
            self.index.delete(filter={"document_id": document_id})
            logger.info(f"Deleted all vectors for document {document_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting document: {e}")
            return False

    def get_stats(self) -> Dict:
        """Get index statistics"""
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vectors": stats.total_vector_count,
                "dimension": stats.dimension,
                "index_fullness": stats.index_fullness,
                "namespaces": dict(stats.namespaces) if stats.namespaces else {}
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}


# Singleton instance
vector_store = VectorStore()
