import numpy as np
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models import MaterialChunk, Material
from app.services.ingestion import ingestion_service


class RAGService:
    """Retrieval-Augmented Generation service"""

    def __init__(self):
        self.top_k = 5  # Number of chunks to retrieve

    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))

    def retrieve_relevant_chunks(
        self,
        query: str,
        course_id: int,
        db: Session,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve most relevant chunks for a query, filtered by course_id
        """
        if top_k is None:
            top_k = self.top_k

        # Generate query embedding
        query_embedding = ingestion_service.embedding_model.encode([query])[0].tolist()

        # Get all chunks for this course
        chunks = db.query(MaterialChunk).filter(
            MaterialChunk.course_id == course_id
        ).all()

        if not chunks:
            return []

        # Calculate similarity for each chunk
        chunk_scores = []
        for chunk in chunks:
            if chunk.embedding:
                similarity = self.cosine_similarity(query_embedding, chunk.embedding)
                chunk_scores.append((chunk, similarity))

        # Sort by similarity and get top k
        chunk_scores.sort(key=lambda x: x[1], reverse=True)
        top_chunks = chunk_scores[:top_k]

        # Format results with metadata
        results = []
        for chunk, score in top_chunks:
            material = db.query(Material).filter(Material.id == chunk.material_id).first()
            results.append({
                "chunk_text": chunk.chunk_text,
                "similarity_score": float(score),
                "material_name": material.filename if material else "Unknown",
                "material_type": material.material_type if material else "Unknown",
                "page_number": chunk.page_number,
                "material_id": chunk.material_id
            })

        return results

    def check_material_coverage(
        self,
        query: str,
        course_id: int,
        db: Session,
        threshold: float = 0.3
    ) -> bool:
        """
        Check if there's sufficient material coverage for a query
        Returns True if relevant material exists, False if gap detected
        """
        results = self.retrieve_relevant_chunks(query, course_id, db, top_k=1)

        if not results or results[0]["similarity_score"] < threshold:
            return False
        return True


# Global instance
rag_service = RAGService()
