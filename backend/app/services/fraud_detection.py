"""
Fraud detection engine using heuristics and image analysis.
"""
import cv2
import numpy as np
from typing import Dict, List
from PIL import Image
from app.models.schemas import FraudIndicator, FraudReport
from loguru import logger


class FraudDetectionEngine:
    """Fraud detection using heuristics and image analysis."""
    
    def __init__(self):
        self.indicators = []
    
    def detect_fraud(self, image: np.ndarray, extracted_data: Dict, 
                    reasoning_result: Dict) -> FraudReport:
        """
        Perform comprehensive fraud detection.
        
        Args:
            image: Preprocessed image as numpy array
            extracted_data: Extracted field data
            reasoning_result: Model reasoning results
            
        Returns:
            FraudReport with detected fraud indicators
        """
        self.indicators = []
        
        # Image-based fraud detection
        self._detect_image_fraud(image)
        
        # Data-based fraud detection
        self._detect_data_fraud(extracted_data)
        
        # Reasoning-based fraud detection
        self._detect_reasoning_fraud(reasoning_result)
        
        # Calculate overall risk
        risk_score = self._calculate_risk_score()
        risk_level = self._determine_risk_level(risk_score)
        is_suspicious = risk_level in ["medium", "high"]
        
        return FraudReport(
            is_suspicious=is_suspicious,
            fraud_indicators=self.indicators,
            overall_risk_score=risk_score,
            risk_level=risk_level,
            analysis_timestamp=cv2.getTickCount() / cv2.getTickFrequency()
        )
    
    def _detect_image_fraud(self, image: np.ndarray):
        """Detect image-based fraud indicators."""
        # Check for blur
        blur_score = self._detect_blur(image)
        if blur_score < 30:
            self.indicators.append(FraudIndicator(
                indicator_type="image_quality",
                description="Document appears excessively blurry",
                severity="medium",
                confidence=0.7,
                location="entire_image"
            ))
        
        # Check for uneven lighting
        if self._detect_uneven_lighting(image):
            self.indicators.append(FraudIndicator(
                indicator_type="lighting",
                description="Uneven lighting detected, possible manipulation",
                severity="low",
                confidence=0.5,
                location="entire_image"
            ))
        
        # Check for cropped regions
        if self._detect_cropped_regions(image):
            self.indicators.append(FraudIndicator(
                indicator_type="cropping",
                description="Possible cropping detected at edges",
                severity="medium",
                confidence=0.6,
                location="edges"
            ))
        
        # Check for multiple faces
        faces = self._detect_faces(image)
        if faces > 1:
            self.indicators.append(FraudIndicator(
                indicator_type="multiple_faces",
                description=f"Multiple faces detected ({faces})",
                severity="high",
                confidence=0.8,
                location="face_region"
            ))
        
        # Check for image artifacts
        if self._detect_artifacts(image):
            self.indicators.append(FraudIndicator(
                indicator_type="artifacts",
                description="Compression or editing artifacts detected",
                severity="medium",
                confidence=0.6,
                location="various"
            ))
        
        # Check for duplicate patterns (possible copy-paste)
        if self._detect_duplicate_regions(image):
            self.indicators.append(FraudIndicator(
                indicator_type="duplicate_regions",
                description="Duplicate regions detected, possible copy-paste",
                severity="high",
                confidence=0.7,
                location="various"
            ))
    
    def _detect_data_fraud(self, data: Dict):
        """Detect data-based fraud indicators."""
        # Check for duplicate fields
        field_values = {}
        for key, value in data.items():
            if value and isinstance(value, str):
                if value in field_values:
                    self.indicators.append(FraudIndicator(
                        indicator_type="duplicate_fields",
                        description=f"Duplicate value found: {value}",
                        severity="medium",
                        confidence=0.8,
                        location=key
                    ))
                field_values[value] = key
        
        # Check for inconsistent dates
        dates = {}
        for key in ["date_of_birth", "issue_date", "expiry_date"]:
            if data.get(key):
                dates[key] = data[key]
        
        if len(dates) >= 2:
            # Validate date ordering
            if "date_of_birth" in dates and "issue_date" in dates:
                # Issue date should be after DOB
                # (simplified check - in production, parse and compare)
                pass
        
        # Check for missing critical fields
        critical_fields = ["document_number", "full_name"]
        missing = [f for f in critical_fields if not data.get(f)]
        if missing:
            self.indicators.append(FraudIndicator(
                indicator_type="missing_fields",
                description=f"Missing critical fields: {', '.join(missing)}",
                severity="high",
                confidence=0.9,
                location="various"
            ))
    
    def _detect_reasoning_fraud(self, reasoning: Dict):
        """Detect fraud based on model reasoning."""
        if reasoning.get("manipulation_detected"):
            self.indicators.append(FraudIndicator(
                indicator_type="model_detected_manipulation",
                description="Model detected possible manipulation",
                severity="high",
                confidence=reasoning.get("confidence_score", 0.5),
                location="various"
            ))
        
        for suspicious_field in reasoning.get("suspicious_fields", []):
            self.indicators.append(FraudIndicator(
                indicator_type="suspicious_field",
                description=f"Suspicious field: {suspicious_field}",
                severity="medium",
                confidence=0.6,
                location=suspicious_field
            ))
        
        if reasoning.get("confidence_score", 1.0) < 0.5:
            self.indicators.append(FraudIndicator(
                indicator_type="low_confidence",
                description="Model has low confidence in extraction",
                severity="medium",
                confidence=0.7,
                location="various"
            ))
    
    def _detect_blur(self, image: np.ndarray) -> float:
        """Detect blur using Laplacian variance."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        return laplacian_var
    
    def _detect_uneven_lighting(self, image: np.ndarray) -> bool:
        """Detect uneven lighting."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate standard deviation of brightness
        std_dev = np.std(gray)
        
        # If standard deviation is high, lighting is uneven
        return std_dev > 60
    
    def _detect_cropped_regions(self, image: np.ndarray) -> bool:
        """Detect if image might be cropped."""
        height, width = image.shape[:2]
        
        # Check edge consistency
        top_edge = image[0:10, :]
        bottom_edge = image[-10:, :]
        left_edge = image[:, 0:10]
        right_edge = image[:, -10:]
        
        # Calculate variance at edges
        edge_variances = [
            np.var(top_edge),
            np.var(bottom_edge),
            np.var(left_edge),
            np.var(right_edge)
        ]
        
        # If edges have very low variance, might be cropped
        return any(v < 100 for v in edge_variances)
    
    def _detect_faces(self, image: np.ndarray) -> int:
        """
        Detect number of faces in image.
        Returns: number of faces detected
        """
        try:
            # Use Haar cascade for face detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Load Haar cascade (will be cached after first use)
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            return len(faces)
        except Exception as e:
            logger.warning(f"Face detection failed: {e}")
            return 0
    
    def _detect_artifacts(self, image: np.ndarray) -> bool:
        """Detect compression or editing artifacts."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect JPEG artifacts using frequency analysis
        f = np.fft.fft2(gray)
        fshift = np.fft.fftshift(f)
        magnitude_spectrum = 20 * np.log(np.abs(fshift) + 1)
        
        # Check for blocking artifacts (regular patterns in frequency domain)
        # Simplified check - in production, use more sophisticated analysis
        return np.std(magnitude_spectrum) > 50
    
    def _detect_duplicate_regions(self, image: np.ndarray) -> bool:
        """
        Detect duplicate regions (possible copy-paste forgery).
        Uses simple block matching.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Divide image into blocks
        block_size = 16
        height, width = gray.shape
        
        if height < block_size * 2 or width < block_size * 2:
            return False
        
        blocks = []
        for y in range(0, height - block_size, block_size):
            for x in range(0, width - block_size, block_size):
                block = gray[y:y+block_size, x:x+block_size]
                blocks.append(block.flatten())
        
        # Check for similar blocks
        for i in range(len(blocks)):
            for j in range(i+1, len(blocks)):
                similarity = np.corrcoef(blocks[i], blocks[j])[0, 1]
                if similarity > 0.95:  # Very high similarity
                    return True
        
        return False
    
    def _calculate_risk_score(self) -> float:
        """Calculate overall risk score from indicators."""
        if not self.indicators:
            return 0.0
        
        total_score = 0.0
        for indicator in self.indicators:
            # Weight by severity
            severity_weight = {
                "low": 0.3,
                "medium": 0.6,
                "high": 1.0
            }.get(indicator.severity, 0.5)
            
            total_score += indicator.confidence * severity_weight
        
        # Normalize to 0-1
        max_score = len(self.indicators) * 1.0
        return min(1.0, total_score / max_score if max_score > 0 else 0.0)
    
    def _determine_risk_level(self, score: float) -> str:
        """Determine risk level from score."""
        if score < 0.3:
            return "low"
        elif score < 0.7:
            return "medium"
        else:
            return "high"
