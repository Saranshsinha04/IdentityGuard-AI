"""
Document extraction service orchestrating VLM models.
"""
import time
from typing import Dict, Any
from PIL import Image
import numpy as np
from datetime import datetime

from app.services.model_factory import ModelFactory
from app.services.validation_engine import ValidationEngine
from app.services.fraud_detection import FraudDetectionEngine
from app.models.schemas import (
    DocumentType, ModelName, ExtractedData, QualityReport,
    ValidationResult, ValidationReport, FraudReport, ReasoningResult,
    ExtractionResponse
)
from loguru import logger


class DocumentExtractor:
    """Main service for document extraction and analysis."""
    
    def __init__(self):
        self.validation_engine = ValidationEngine()
        self.fraud_engine = FraudDetectionEngine()
    
    def extract_document(self, image: Image.Image, processed_image: np.ndarray,
                        quality_report: Dict[str, Any],
                        model_name: ModelName = ModelName.FLORENCE2) -> ExtractionResponse:
        """
        Complete document extraction pipeline.
        
        Args:
            image: Original PIL Image
            processed_image: Preprocessed numpy array
            quality_report: Quality assessment report
            model_name: VLM model to use
            
        Returns:
            Complete extraction response
        """
        start_time = time.time()
        
        try:
            # Get model
            model = ModelFactory.get_model(model_name)
            
            # Stage 2: Extract structured data
            logger.info("Starting document extraction")
            extracted_data = self._extract_fields(model, image)
            
            # Stage 3: Perform reasoning
            logger.info("Starting reasoning")
            reasoning = self._perform_reasoning(model, image)
            
            # Stage 4: Validate extracted data
            logger.info("Starting validation")
            validation_report = self.validation_engine.validate_document(
                extracted_data.document_type,
                extracted_data.dict(exclude_unset=True)
            )
            
            # Stage 5: Fraud detection
            logger.info("Starting fraud detection")
            fraud_report = self.fraud_engine.detect_fraud(
                processed_image,
                extracted_data.dict(exclude_unset=True),
                reasoning.dict()
            )
            
            inference_time = (time.time() - start_time) * 1000
            
            # Build response
            response = ExtractionResponse(
                success=True,
                model_used=model_name,
                extracted_data=extracted_data,
                quality_report=QualityReport(**quality_report),
                reasoning=reasoning,
                validation_report=validation_report,
                fraud_report=fraud_report,
                inference_time_ms=inference_time,
                processing_timestamp=datetime.now().isoformat()
            )
            
            logger.info(f"Extraction completed in {inference_time:.2f}ms")
            return response
            
        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            inference_time = (time.time() - start_time) * 1000
            
            return ExtractionResponse(
                success=False,
                model_used=model_name,
                extracted_data=ExtractedData(document_type=DocumentType.UNKNOWN),
                quality_report=QualityReport(**quality_report),
                reasoning=ReasoningResult(
                    is_valid=False,
                    reasoning=f"Extraction failed: {str(e)}",
                    suspicious_fields=[],
                    missing_fields=[],
                    manipulation_detected=False,
                    inconsistencies=[],
                    confidence_score=0.0
                ),
                validation_report=ValidationReport(
                    is_valid=False,
                    field_validations=[],
                    overall_confidence=0.0,
                    validation_timestamp=datetime.now().isoformat()
                ),
                fraud_report=FraudReport(
                    is_suspicious=False,
                    fraud_indicators=[],
                    overall_risk_score=0.0,
                    risk_level="low",
                    analysis_timestamp=datetime.now().isoformat()
                ),
                inference_time_ms=inference_time,
                processing_timestamp=datetime.now().isoformat()
            )
    
    def _extract_fields(self, model, image: Image.Image) -> ExtractedData:
        """Extract structured fields using VLM."""
        prompt = "Extract all information from this identity document"
        result = model.extract(image, prompt)
        
        # Parse extracted fields
        fields = result.get("extracted_fields", {})
        
        # Determine document type
        doc_type_str = fields.get("document_type", "unknown").lower()
        document_type = self._map_document_type(doc_type_str)
        
        # Build extracted data
        extracted_data = ExtractedData(
            document_type=document_type,
            full_name=fields.get("full_name"),
            date_of_birth=self._parse_date(fields.get("date_of_birth")),
            father_name=fields.get("father_name"),
            address=fields.get("address"),
            gender=fields.get("gender"),
            document_number=fields.get("document_number"),
            expiry_date=self._parse_date(fields.get("expiry_date")),
            issue_date=self._parse_date(fields.get("issue_date")),
            issuing_authority=fields.get("issuing_authority"),
            nationality=fields.get("nationality"),
            mrz=fields.get("mrz"),
            confidence_scores={
                "overall": result.get("confidence", 0.0)
            }
        )
        
        return extracted_data
    
    def _perform_reasoning(self, model, image: Image.Image) -> ReasoningResult:
        """Perform reasoning over document."""
        prompt = "Analyze this document for validity and potential fraud"
        result = model.reason(image, prompt)
        
        return ReasoningResult(**result)
    
    def _map_document_type(self, type_str: str) -> DocumentType:
        """Map string to DocumentType enum."""
        type_mapping = {
            "aadhaar": DocumentType.AADHAAR,
            "pan": DocumentType.PAN,
            "passport": DocumentType.PASSPORT,
            "driving_license": DocumentType.DRIVING_LICENSE,
            "drivinglicence": DocumentType.DRIVING_LICENSE,
            "voter_id": DocumentType.VOTER_ID,
            "voterid": DocumentType.VOTER_ID,
            "bank_statement": DocumentType.BANK_STATEMENT,
            "salary_slip": DocumentType.SALARY_SLIP,
            "invoice": DocumentType.INVOICE,
            "utility_bill": DocumentType.UTILITY_BILL,
        }
        
        return type_mapping.get(type_str, DocumentType.UNKNOWN)
    
    def _parse_date(self, date_str: str) -> Any:
        """Parse date string to date object."""
        if not date_str:
            return None
        
        from datetime import datetime
        formats = ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%y"]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        return None
