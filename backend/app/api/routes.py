"""
FastAPI routes for document intelligence API.
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
import io
from PIL import Image
import numpy as np

from app.models.schemas import (
    ModelName, ExtractionResponse, ValidationReport, FraudReport,
    ModelComparison, HealthResponse, FaceMatchResult
)
from app.services.document_extractor import DocumentExtractor
from app.services.model_factory import ModelFactory
from app.services.face_verification import FaceVerificationService
from app.utils.image_processing import ImageProcessor
from app.core.logging import app_logger
from app.core.config import settings


router = APIRouter(prefix=settings.API_PREFIX)
document_extractor = DocumentExtractor()
image_processor = ImageProcessor()
face_service = FaceVerificationService()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    import torch
    
    models_loaded = ModelFactory.list_models()
    gpu_available = torch.cuda.is_available()
    gpu_memory = None
    
    if gpu_available:
        gpu_memory = torch.cuda.memory_allocated() / (1024 * 1024)
    
    return HealthResponse(
        status="healthy",
        version=settings.APP_VERSION,
        models_loaded=models_loaded,
        gpu_available=gpu_available,
        gpu_memory_used=int(gpu_memory) if gpu_memory else None
    )


@router.get("/models")
async def list_models():
    """List available models."""
    return {
        "available_models": ModelFactory.list_models(),
        "default_model": settings.DEFAULT_MODEL
    }


@router.post("/extract", response_model=ExtractionResponse)
async def extract_document(
    file: UploadFile = File(...),
    model: ModelName = Form(ModelName.FLORENCE2)
):
    """
    Extract information from identity document.
    
    Args:
        file: Image file of the document
        model: VLM model to use (florence2 or qwen2_vl)
    
    Returns:
        ExtractionResponse with extracted data, quality report, validation, and fraud analysis
    """
    try:
        # Validate file type
        if not file.filename.lower().endswith(tuple(settings.ALLOWED_EXTENSIONS)):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Allowed: {settings.ALLOWED_EXTENSIONS}"
            )
        
        # Read file
        contents = await file.read()
        
        if len(contents) > settings.MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size: {settings.MAX_IMAGE_SIZE} bytes"
            )
        
        # Process image
        processed_image, quality_report = image_processor.preprocess_image(contents)
        
        # Convert to PIL Image for VLM
        pil_image = Image.fromarray(cv2.cvtColor(processed_image, cv2.COLOR_BGR2RGB))
        
        # Extract document
        result = document_extractor.extract_document(
            pil_image,
            processed_image,
            quality_report,
            model
        )
        
        app_logger.info(f"Extraction completed with model {model}")
        return result
        
    except Exception as e:
        app_logger.error(f"Extraction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/quality-check")
async def quality_check(file: UploadFile = File(...)):
    """
    Perform quality assessment on document image.
    
    Args:
        file: Image file
    
    Returns:
        Quality report with blur, brightness, contrast, etc.
    """
    try:
        contents = await file.read()
        image = image_processor.load_image(contents)
        quality_report = image_processor.assess_quality(image)
        
        return quality_report
        
    except Exception as e:
        app_logger.error(f"Quality check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify", response_model=ValidationReport)
async def verify_document(
    file: UploadFile = File(...),
    model: ModelName = Form(ModelName.FLORENCE2)
):
    """
    Validate extracted document data against rules.
    
    Args:
        file: Image file of the document
        model: VLM model to use
    
    Returns:
        ValidationReport with field-level validation results
    """
    try:
        # Extract first
        extract_result = await extract_document(file, model)
        
        # Return validation report from extraction
        return extract_result.validation_report
        
    except Exception as e:
        app_logger.error(f"Verification error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/fraud-check", response_model=FraudReport)
async def fraud_check(
    file: UploadFile = File(...),
    model: ModelName = Form(ModelName.FLORENCE2)
):
    """
    Perform fraud detection on document.
    
    Args:
        file: Image file of the document
        model: VLM model to use
    
    Returns:
        FraudReport with detected fraud indicators
    """
    try:
        # Extract first
        extract_result = await extract_document(file, model)
        
        # Return fraud report from extraction
        return extract_result.fraud_report
        
    except Exception as e:
        app_logger.error(f"Fraud check error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/face-match", response_model=FaceMatchResult)
async def face_match(
    document: UploadFile = File(...),
    selfie: UploadFile = File(...)
):
    """
    Verify document photo with selfie.
    
    Args:
        document: Document image file
        selfie: Selfie image file
    
    Returns:
        FaceMatchResult with similarity and match status
    """
    try:
        # Read images
        doc_contents = await document.read()
        selfie_contents = await selfie.read()
        
        # Load images
        doc_image = image_processor.load_image(doc_contents)
        selfie_image = image_processor.load_image(selfie_contents)
        
        # Verify faces
        result = face_service.verify_document_with_selfie(doc_image, selfie_image)
        
        app_logger.info(f"Face match completed: match={result.match}")
        return result
        
    except Exception as e:
        app_logger.error(f"Face match error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare-models", response_model=ModelComparison)
async def compare_models(file: UploadFile = File(...)):
    """
    Compare extraction results between Florence-2 and Qwen2.5-VL.
    
    Args:
        file: Image file of the document
    
    Returns:
        ModelComparison with benchmark results
    """
    try:
        # Extract with both models
        florence_result = await extract_document(file, ModelName.FLORENCE2)
        qwen_result = await extract_document(file, ModelName.QWEN2_VL)
        
        # Compare results
        comparison = {
            "florence2": {
                "inference_time_ms": florence_result.inference_time_ms,
                "overall_confidence": florence_result.validation_report.overall_confidence,
                "fraud_risk_score": florence_result.fraud_report.overall_risk_score
            },
            "qwen2_vl": {
                "inference_time_ms": qwen_result.inference_time_ms,
                "overall_confidence": qwen_result.validation_report.overall_confidence,
                "fraud_risk_score": qwen_result.fraud_report.overall_risk_score
            }
        }
        
        # Determine winner based on confidence and speed
        florence_score = florence_result.validation_report.overall_confidence
        qwen_score = qwen_result.validation_report.overall_confidence
        
        winner = ModelName.FLORENCE2 if florence_score >= qwen_score else ModelName.QWEN2_VL
        
        return ModelComparison(
            benchmark_results=[comparison["florence2"], comparison["qwen2_vl"]],
            winner=winner,
            comparison_table=comparison,
            recommendations=[
                f"{winner.value} showed higher confidence for this document",
                "Consider using Florence-2 for faster inference",
                "Consider using Qwen2-VL for more detailed reasoning"
            ]
        )
        
    except Exception as e:
        app_logger.error(f"Model comparison error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/benchmark")
async def run_benchmark():
    """
    Run comprehensive benchmark on available models.
    
    Returns:
        Benchmark results with accuracy, speed, memory metrics
    """
    try:
        # This would run a full benchmark on a test dataset
        # For now, return placeholder
        return {
            "status": "benchmark_not_implemented",
            "message": "Full benchmark requires test dataset. Use /compare-models for single document comparison."
        }
        
    except Exception as e:
        app_logger.error(f"Benchmark error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Import cv2 for image conversion
import cv2
