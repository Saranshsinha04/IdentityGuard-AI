"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import date
from enum import Enum


class DocumentType(str, Enum):
    """Supported document types."""
    AADHAAR = "aadhaar"
    PAN = "pan"
    PASSPORT = "passport"
    DRIVING_LICENSE = "driving_license"
    VOTER_ID = "voter_id"
    BANK_STATEMENT = "bank_statement"
    SALARY_SLIP = "salary_slip"
    INVOICE = "invoice"
    UTILITY_BILL = "utility_bill"
    UNKNOWN = "unknown"


class ModelName(str, Enum):
    """Supported VLM models."""
    FLORENCE2 = "florence2"
    QWEN2_VL = "qwen2_vl"


class QualityReport(BaseModel):
    """Image quality assessment report."""
    blur_score: float = Field(..., description="Blur detection score (0-100)")
    brightness: float = Field(..., description="Average brightness (0-255)")
    contrast: float = Field(..., description="Image contrast")
    sharpness: float = Field(..., description="Sharpness score")
    noise_level: float = Field(..., description="Estimated noise level")
    orientation_correct: bool = Field(..., description="Whether orientation is correct")
    has_perspective_issues: bool = Field(..., description="Whether perspective correction was needed")
    overall_quality: str = Field(..., description="Overall quality: good, fair, poor")
    dimensions: Dict[str, int] = Field(..., description="Image dimensions")
    file_size: int = Field(..., description="File size in bytes")


class ExtractedData(BaseModel):
    """Structured extracted data from document."""
    document_type: DocumentType
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    father_name: Optional[str] = None
    address: Optional[str] = None
    gender: Optional[str] = None
    document_number: Optional[str] = None
    expiry_date: Optional[date] = None
    issue_date: Optional[date] = None
    issuing_authority: Optional[str] = None
    nationality: Optional[str] = None
    mrz: Optional[str] = None
    additional_fields: Dict[str, Any] = Field(default_factory=dict)
    confidence_scores: Dict[str, float] = Field(default_factory=dict)


class ValidationResult(BaseModel):
    """Validation result for a field."""
    field: str
    is_valid: bool
    error_message: Optional[str] = None
    expected_format: Optional[str] = None
    actual_value: Optional[str] = None


class ValidationReport(BaseModel):
    """Complete validation report."""
    is_valid: bool
    field_validations: List[ValidationResult]
    overall_confidence: float
    validation_timestamp: str


class FraudIndicator(BaseModel):
    """Individual fraud indicator."""
    indicator_type: str
    description: str
    severity: str  # low, medium, high
    confidence: float
    location: Optional[str] = None


class FraudReport(BaseModel):
    """Complete fraud detection report."""
    is_suspicious: bool
    fraud_indicators: List[FraudIndicator]
    overall_risk_score: float
    risk_level: str  # low, medium, high
    analysis_timestamp: str


class ReasoningResult(BaseModel):
    """Model reasoning output."""
    is_valid: bool
    reasoning: str
    suspicious_fields: List[str]
    missing_fields: List[str]
    manipulation_detected: bool
    inconsistencies: List[str]
    confidence_score: float


class ExtractionResponse(BaseModel):
    """Complete extraction response."""
    success: bool
    model_used: ModelName
    extracted_data: ExtractedData
    quality_report: QualityReport
    reasoning: ReasoningResult
    validation_report: ValidationReport
    fraud_report: FraudReport
    inference_time_ms: float
    processing_timestamp: str


class FaceMatchResult(BaseModel):
    """Face verification result."""
    match: bool
    similarity_score: float
    confidence: float
    embedding_distance: float


class BenchmarkResult(BaseModel):
    """Benchmark result for model comparison."""
    model: ModelName
    extraction_accuracy: float
    field_accuracy: Dict[str, float]
    precision: float
    recall: float
    f1_score: float
    avg_latency_ms: float
    avg_gpu_memory_mb: float
    avg_cpu_usage_percent: float
    hallucination_rate: float


class ModelComparison(BaseModel):
    """Model comparison results."""
    benchmark_results: List[BenchmarkResult]
    winner: ModelName
    comparison_table: Dict[str, Any]
    recommendations: List[str]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    models_loaded: List[str]
    gpu_available: bool
    gpu_memory_used: Optional[int] = None
