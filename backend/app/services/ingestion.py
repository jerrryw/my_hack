import os
import re
from typing import List, Tuple
from PyPDF2 import PdfReader
from sentence_transformers import SentenceTransformer
from sqlalchemy.orm import Session
from app.models import Material, MaterialChunk


class IngestionService:
    """Service for ingesting and processing course materials"""

    def __init__(self):
        # Use a sentence transformer model for embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.chunk_size = 500  # words per chunk
        self.chunk_overlap = 50  # words overlap

    def extract_text_from_pdf(self, file_path: str) -> List[Tuple[int, str]]:
        """Extract text from PDF, returns list of (page_number, text)"""
        try:
            reader = PdfReader(file_path)
            pages = []
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text.strip():
                    pages.append((i + 1, text))
            return pages
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

    def chunk_text(self, pages: List[Tuple[int, str]]) -> List[Tuple[int, str, int]]:
        """
        Chunk text into smaller pieces for embedding
        Returns list of (page_number, chunk_text, chunk_index)
        """
        chunks = []
        chunk_index = 0

        for page_num, text in pages:
            # Split into words
            words = text.split()

            # Create overlapping chunks
            for i in range(0, len(words), self.chunk_size - self.chunk_overlap):
                chunk_words = words[i:i + self.chunk_size]
                if len(chunk_words) < 50:  # Skip very small chunks
                    continue

                chunk_text = ' '.join(chunk_words)
                chunks.append((page_num, chunk_text, chunk_index))
                chunk_index += 1

        return chunks

    def embed_chunks(self, chunks: List[str]) -> List[List[float]]:
        """Generate embeddings for text chunks"""
        embeddings = self.embedding_model.encode(chunks)
        return embeddings.tolist()

    def process_material(self, material_id: int, file_path: str, course_id: int, db: Session):
        """
        Full ingestion pipeline: extract → chunk → embed → store
        """
        try:
            # Update status
            material = db.query(Material).filter(Material.id == material_id).first()
            material.processing_status = "processing"
            db.commit()

            # Step 1: Extract text from PDF
            pages = self.extract_text_from_pdf(file_path)

            # Step 2: Chunk the text
            chunks = self.chunk_text(pages)

            # Step 3: Generate embeddings
            chunk_texts = [chunk[1] for chunk in chunks]
            embeddings = self.embed_chunks(chunk_texts)

            # Step 4: Store in database
            for (page_num, chunk_text, chunk_idx), embedding in zip(chunks, embeddings):
                chunk = MaterialChunk(
                    material_id=material_id,
                    course_id=course_id,
                    chunk_text=chunk_text,
                    chunk_index=chunk_idx,
                    page_number=page_num,
                    embedding=embedding
                )
                db.add(chunk)

            # Update status to completed
            material.processing_status = "completed"
            db.commit()

        except Exception as e:
            # Mark as failed
            material = db.query(Material).filter(Material.id == material_id).first()
            material.processing_status = "failed"
            db.commit()
            raise Exception(f"Processing failed: {str(e)}")


# Global instance
ingestion_service = IngestionService()
