# IdentityGuard AI

<div align="center">

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1+-red.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

**A Vision-Language Document Intelligence Platform for Identity Verification and Fraud Detection**

[Features](#-features) • [Architecture](#-architecture) • [Installation](#-installation) • [Usage](#-usage) • [API](#-api) • [Evaluation](#-evaluation) • [Contributing](#-contributing)

</div>

---

## 📋 Problem Statement

Traditional OCR systems fail to understand the semantic content of identity documents, leading to poor extraction accuracy and limited fraud detection capabilities. IdentityGuard AI leverages state-of-the-art Vision Language Models (VLMs) to perform reasoning over both images and text, enabling:

- **Structured Information Extraction**: Extract fields with semantic understanding
- **Document Validation**: Rule-based validation with format checking
- **Fraud Detection**: AI-powered anomaly detection and manipulation analysis
- **Research Benchmarking**: Comprehensive evaluation and model comparison

## 🎯 Motivation

Organizations like HyperVerge, OpenAI, Microsoft, and Google require production-grade document intelligence systems that go beyond simple OCR. IdentityGuard AI provides:

- **Applied AI Research**: Experimentation, evaluation, and production-ready engineering
- **Model Comparison**: Benchmark Florence-2 vs Qwen2.5-VL and future models
- **Extensibility**: Easy addition of new document types and VLMs
- **Reproducibility**: Fixed seeds, configuration files, and experiment tracking

## ✨ Features

### Core Capabilities

- **Multi-Model Support**: Florence-2, Qwen2.5-VL (extensible to Donut, InternVL, LLaVA, Pixtral)
- **Document Types**: Aadhaar, PAN, Passport, Driving License, Voter ID, Bank Statements, Salary Slips, Invoices, Utility Bills
- **Image Processing**: Blur detection, brightness correction, perspective correction, quality scoring
- **Structured Extraction**: JSON output with confidence scores
- **Reasoning Engine**: Validity assessment, suspicious field detection, manipulation analysis
- **Validation Engine**: Format validation (PAN, Aadhaar, Passport), date validation, checksum verification
- **Fraud Detection**: Duplicate fields, tampered fonts, blurred regions, cropped signatures, image artifacts
- **Face Verification**: ArcFace/InsightFace-based selfie matching
- **Evaluation Framework**: Precision, Recall, F1, latency, GPU memory, CPU usage metrics
- **Benchmarking System**: Model comparison with accuracy, speed, memory analysis
- **Prompt Engineering**: Multiple prompt versions for A/B testing
- **Explainability**: Attention heatmaps, confidence visualization, reasoning summaries

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (Next.js)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Document     │  │ Results     │  │ Model       │          │
│  │ Upload      │  │ Display     │  │ Comparison  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Gateway (Nginx)                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Image        │  │ VLM          │  │ Validation   │          │
│  │ Processing   │  │ Models       │  │ Engine       │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Fraud        │  │ Face        │  │ Explainable  │          │
│  │ Detection   │  │ Verification│  │ AI           │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Vision Language Models                        │
│  ┌──────────────┐              ┌──────────────┐                │
│  │ Florence-2   │              │ Qwen2.5-VL   │                │
│  └──────────────┘              └──────────────┘                │
└─────────────────────────────────────────────────────────────────┘
```

## 📦 Installation

### Prerequisites

- Python 3.10+
- Node.js 18+
- CUDA 11.8+ (for GPU support)
- Docker (optional)

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Configure your settings in .env
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local

# Configure API URL in .env.local
```

### Docker Setup

```bash
# For GPU systems
docker-compose up -d

# For CPU-only systems
docker-compose -f docker-compose.cpu.yml up -d
```

## 🚀 Usage

### Starting the Backend

```bash
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Starting the Frontend

```bash
cd frontend
npm run dev
```

### API Endpoints

#### Extract Document Information

```bash
curl -X POST "http://localhost:8000/api/v1/extract" \
  -F "file=@document.jpg" \
  -F "model=florence2"
```

#### Quality Check

```bash
curl -X POST "http://localhost:8000/api/v1/quality-check" \
  -F "file=@document.jpg"
```

#### Validate Document

```bash
curl -X POST "http://localhost:8000/api/v1/verify" \
  -F "file=@document.jpg" \
  -F "model=florence2"
```

#### Fraud Detection

```bash
curl -X POST "http://localhost:8000/api/v1/fraud-check" \
  -F "file=@document.jpg" \
  -F "model=florence2"
```

#### Face Verification

```bash
curl -X POST "http://localhost:8000/api/v1/face-match" \
  -F "document=@document.jpg" \
  -F "selfie=@selfie.jpg"
```

#### Model Comparison

```bash
curl -X POST "http://localhost:8000/api/v1/compare-models" \
  -F "file=@document.jpg"
```

## 📊 Evaluation

### Running Evaluation

```python
from evaluation.evaluator import DocumentEvaluator
from benchmarks.benchmark import ModelBenchmark

# Evaluate on dataset
evaluator = DocumentEvaluator()
results = evaluator.evaluate_dataset(
    dataset_path="./datasets/test",
    model="florence2",
    ground_truth=pd.read_csv("./datasets/ground_truth.csv")
)

# Benchmark models
benchmark = ModelBenchmark()
comparison = benchmark.benchmark_models(
    test_images=["doc1.jpg", "doc2.jpg"],
    models=["florence2", "qwen2_vl"]
)
```

### Metrics

- **Extraction Accuracy**: Field-level extraction correctness
- **Precision/Recall/F1**: Standard classification metrics
- **Latency**: Inference time (ms)
- **GPU Memory**: Memory usage (MB)
- **CPU Usage**: Processor utilization (%)
- **Hallucination Rate**: False positive extractions

## 🔬 Research

### Model Comparison

| Model | Accuracy | Latency | GPU Memory | Strengths |
|-------|----------|---------|------------|-----------|
| Florence-2 | High | Low | Low | Fast inference, good OCR |
| Qwen2.5-VL | Very High | Medium | High | Better reasoning, detailed extraction |

### Prompt Engineering

We implement 5 prompt versions for A/B testing:

1. **V1 Basic**: Simple extraction prompt
2. **V2 Detailed**: Comprehensive field list
3. **V3 JSON Only**: Strict JSON output
4. **V4 Reasoning**: Step-by-step analysis
5. **V5 Chain-of-Thought**: Decomposed reasoning

### Dataset

The system supports custom datasets for evaluation. Expected format:

```csv
image_name,document_type,full_name,document_number,date_of_birth,address
doc1.jpg,aadhaar,John Doe,123456789012,01/01/1990,"123 Main St"
doc2.jpg,pan,JANE DOE,ABCDE1234F,15/06/1985,"456 Oak Ave"
```

## 📖 Documentation

- [API Documentation](http://localhost:8000/docs) - Interactive Swagger UI
- [System Design](docs/SYSTEM_DESIGN.md) - Detailed architecture
- [Model Cards](docs/MODEL_CARDS.md) - Model specifications
- [Experiment Logs](experiments/) - Experiment tracking
- [Prompt Versions](prompts/) - Prompt templates

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt
npm install

# Run tests
pytest backend/tests/
npm test

# Format code
black backend/
npm run lint
```

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Florence-2 by Microsoft
- Qwen2.5-VL by Alibaba Cloud
- InsightFace for face recognition
- Hugging Face Transformers

## 🔮 Future Work

- [ ] Synthetic document generation for testing
- [ ] Multilingual document support
- [ ] Batch document processing
- [ ] Active learning loop
- [ ] RAG over uploaded documents
- [ ] LoRA fine-tuning pipeline
- [ ] ONNX/TensorRT export
- [ ] Kubernetes deployment

## 📞 Contact

For questions and support, please open an issue on GitHub.

---

<div align="center">

**Built with ❤️ for applied AI research**

</div>
