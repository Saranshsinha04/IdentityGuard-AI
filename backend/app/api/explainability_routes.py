"""
Explainability API routes.
"""
from fastapi import APIRouter, HTTPException
from app.services.explainability import ExplainabilityEngine
from app.models.schemas import ExtractionResponse
from loguru import logger

router = APIRouter()
explainability_engine = ExplainabilityEngine()


@router.post("/explain")
async def generate_explanation(extraction_result: ExtractionResponse):
    """
    Generate explanation for extraction result.
    
    Args:
        extraction_result: Full extraction result from /extract endpoint
    
    Returns:
        Explanation report with visualizations and summaries
    """
    try:
        report = explainability_engine.generate_explanation_report(
            extraction_result.dict()
        )
        return report
    except Exception as e:
        logger.error(f"Explanation generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
