"""
Face verification service using InsightFace/ArcFace.
"""
import cv2
import numpy as np
from typing import Tuple, Optional
from PIL import Image
from app.models.schemas import FaceMatchResult
from loguru import logger


class FaceVerificationService:
    """Face verification using InsightFace."""
    
    def __init__(self):
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load InsightFace model."""
        try:
            import insightface
            from insightface.app import FaceAnalysis
            
            logger.info("Loading InsightFace model")
            self.model = FaceAnalysis(name='buffalo_l')
            self.model.prepare(ctx_id=0, det_size=(640, 640))
            logger.info("InsightFace model loaded successfully")
            
        except ImportError:
            logger.warning("InsightFace not installed, face verification unavailable")
            self.model = None
        except Exception as e:
            logger.error(f"Failed to load InsightFace model: {e}")
            self.model = None
    
    def extract_face(self, image: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract face from document image.
        
        Args:
            image: Document image as numpy array
            
        Returns:
            Face embedding or None if no face detected
        """
        if self.model is None:
            logger.warning("Face model not loaded")
            return None
        
        try:
            faces = self.model.get(image)
            
            if len(faces) == 0:
                logger.warning("No face detected in document")
                return None
            
            if len(faces) > 1:
                logger.warning(f"Multiple faces detected ({len(faces)}), using largest")
            
            # Get the largest face
            face = max(faces, key=lambda f: f.bbox[2] * f.bbox[3])
            
            return face.embedding
            
        except Exception as e:
            logger.error(f"Face extraction failed: {e}")
            return None
    
    def compare_faces(self, face1_embedding: np.ndarray, 
                     face2_embedding: np.ndarray) -> FaceMatchResult:
        """
        Compare two face embeddings.
        
        Args:
            face1_embedding: First face embedding
            face2_embedding: Second face embedding
            
        Returns:
            FaceMatchResult with comparison results
        """
        if face1_embedding is None or face2_embedding is None:
            return FaceMatchResult(
                match=False,
                similarity_score=0.0,
                confidence=0.0,
                embedding_distance=1.0
            )
        
        # Calculate cosine similarity
        similarity = self._cosine_similarity(face1_embedding, face2_embedding)
        
        # Calculate Euclidean distance
        distance = np.linalg.norm(face1_embedding - face2_embedding)
        
        # Determine match based on threshold
        threshold = 0.4  # Typical threshold for face verification
        is_match = similarity > threshold
        
        # Confidence based on similarity
        confidence = min(1.0, max(0.0, (similarity - threshold) / (1.0 - threshold) + 0.5))
        
        return FaceMatchResult(
            match=is_match,
            similarity_score=float(similarity),
            confidence=float(confidence),
            embedding_distance=float(distance)
        )
    
    def verify_document_with_selfie(self, document_image: np.ndarray,
                                   selfie_image: np.ndarray) -> FaceMatchResult:
        """
        Verify document photo with selfie.
        
        Args:
            document_image: Document image
            selfie_image: Selfie image
            
        Returns:
            FaceMatchResult with verification results
        """
        # Extract face from document
        doc_embedding = self.extract_face(document_image)
        
        # Extract face from selfie
        selfie_embedding = self.extract_face(selfie_image)
        
        # Compare faces
        return self.compare_faces(doc_embedding, selfie_embedding)
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)
