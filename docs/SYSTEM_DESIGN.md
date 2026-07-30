# System Design

## Overview

IdentityGuard AI is a distributed system comprising a Next.js frontend, FastAPI backend, and Vision Language Models for document intelligence.

## Architecture

### Components

#### Frontend (Next.js)
- **Purpose**: User interface for document upload and result display
- **Tech Stack**: Next.js 14, React, TypeScript, Tailwind CSS, Lucide Icons
- **Features**: Drag-and-drop upload, model selection, dark mode, result visualization

#### Backend (FastAPI)
- **Purpose**: API server for document processing
- **Tech Stack**: FastAPI, PyTorch, Transformers, OpenCV, InsightFace
- **Features**: Image processing, VLM inference, validation, fraud detection

#### VLM Models
- **Florence-2**: Microsoft's vision-language model for OCR and captioning
- **Qwen2.5-VL**: Alibaba's multimodal model for detailed extraction

### Data Flow

```
User Upload → Frontend → API Gateway → Backend → VLM Model → Processing Pipeline → Response → Frontend
```

## Module Design

### Image Processing Module

**Location**: `backend/app/utils/image_processing.py`

**Responsibilities**:
- Image loading and decoding
- Orientation detection and correction
- Blur detection using Laplacian variance
- Brightness and contrast analysis
- Perspective correction
- Document cropping
- Quality scoring

**Key Functions**:
- `preprocess_image()`: Complete preprocessing pipeline
- `assess_quality()`: Quality metrics calculation
- `detect_orientation()`: Rotation detection
- `correct_perspective()`: Perspective transformation

### VLM Module

**Location**: `backend/app/models/`

**Design Pattern**: Factory pattern for model instantiation

**Base Class**: `BaseVLM`
- Abstract interface for all VLM implementations
- Common preprocessing and postprocessing
- Model information retrieval

**Implementations**:
- `Florence2Model`: OCR-focused extraction
- `Qwen2VLModel`: Reasoning-focused extraction

### Validation Engine

**Location**: `backend/app/services/validation_engine.py`

**Responsibilities**:
- Format validation (regex patterns)
- Date validation and consistency
- Checksum verification
- Age validation
- Expiry checking

**Supported Documents**:
- PAN: 5 letters + 4 digits + 1 letter
- Aadhaar: 12 digits with Verhoeff checksum
- Passport: Country-specific formats
- Driving License: State-specific formats
- Voter ID: 3 letters + 7 digits

### Fraud Detection Engine

**Location**: `backend/app/services/fraud_detection.py`

**Detection Methods**:
- Image-based: blur, lighting, cropping, artifacts, duplicate regions
- Data-based: duplicate fields, missing fields, inconsistent dates
- Reasoning-based: model-detected manipulation, suspicious fields

**Risk Calculation**:
- Weighted scoring based on severity
- Risk levels: low, medium, high
- Confidence calibration

### Evaluation Framework

**Location**: `evaluation/evaluator.py`

**Metrics**:
- Extraction accuracy (field-level)
- Precision, Recall, F1
- Latency (ms)
- GPU memory (MB)
- CPU usage (%)
- Hallucination rate

**Output**:
- CSV reports with detailed results
- JSON summary with aggregate metrics

### Benchmarking System

**Location**: `benchmarks/benchmark.py`

**Capabilities**:
- Multi-model comparison
- Performance profiling
- Resource usage tracking
- Statistical analysis

**Output**:
- Comparison tables
- Winner determination
- Recommendations

## API Design

### REST Endpoints

#### Document Operations
- `POST /api/v1/extract`: Extract information from document
- `POST /api/v1/quality-check`: Assess image quality
- `POST /api/v1/verify`: Validate extracted data
- `POST /api/v1/fraud-check`: Detect fraud indicators

#### Face Operations
- `POST /api/v1/face-match`: Verify document with selfie

#### Model Operations
- `POST /api/v1/compare-models`: Compare model performance
- `POST /api/v1/benchmark`: Run comprehensive benchmark
- `GET /api/v1/models`: List available models
- `GET /api/v1/health`: Health check

### Response Format

All responses follow a consistent structure:

```json
{
  "success": true,
  "data": { ... },
  "metadata": {
    "timestamp": "2026-07-31T00:00:00Z",
    "model_used": "florence2",
    "inference_time_ms": 1234
  }
}
```

## Database Schema

Currently, the system is stateless. Future versions may include:

### Documents Table
```sql
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    filename VARCHAR(255),
    file_path TEXT,
    document_type VARCHAR(50),
    uploaded_at TIMESTAMP,
    processed_at TIMESTAMP,
    status VARCHAR(50)
);
```

### Extractions Table
```sql
CREATE TABLE extractions (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id),
    model_used VARCHAR(50),
    extracted_data JSONB,
    confidence_score FLOAT,
    created_at TIMESTAMP
);
```

### Validations Table
```sql
CREATE TABLE validations (
    id UUID PRIMARY KEY,
    extraction_id UUID REFERENCES extractions(id),
    is_valid BOOLEAN,
    field_validations JSONB,
    overall_confidence FLOAT,
    created_at TIMESTAMP
);
```

## Security Considerations

### Input Validation
- File type validation
- File size limits (10MB)
- Image dimension constraints
- Malicious file scanning

### API Security
- Rate limiting
- CORS configuration
- Input sanitization
- Error message sanitization

### Data Privacy
- No data persistence (current)
- Optional encryption for sensitive fields
- GDPR compliance considerations

## Performance Optimization

### Caching
- Model instance caching
- Processed image caching
- Validation rule caching

### Async Processing
- Async I/O for file operations
- Background task queue for batch processing
- Streaming responses for large files

### GPU Optimization
- Batch inference
- Mixed precision (FP16)
- Model quantization (future)

## Scalability

### Horizontal Scaling
- Stateless backend design
- Load balancer support
- Container orchestration ready

### Vertical Scaling
- GPU resource allocation
- Memory optimization
- CPU core utilization

## Monitoring

### Logging
- Structured logging with Loguru
- Request/response logging
- Error tracking
- Performance metrics

### Metrics
- Prometheus integration (future)
- Custom metrics for:
  - Inference latency
  - Model accuracy
  - Resource usage
  - Error rates

## Deployment

### Docker
- Multi-stage builds
- Volume mounts for models and logs
- Health checks
- Resource limits

### Kubernetes (Future)
- Helm charts
- Horizontal Pod Autoscaling
- ConfigMaps and Secrets
- Ingress configuration

## Future Enhancements

### Short-term
- Database integration
- Authentication/authorization
- Batch processing API
- WebSocket for real-time updates

### Long-term
- Microservices architecture
- Event-driven processing
- Distributed inference
- Edge deployment
