# Model Cards

## Florence-2

### Model Information
- **Name**: Florence-2-large
- **Provider**: Microsoft
- **Architecture**: Vision-Language Transformer
- **Parameters**: ~2.3B
- **License**: MIT

### Capabilities
- OCR (Optical Character Recognition)
- Object Detection
- Image Captioning
- Visual Grounding
- Referring Expression Comprehension

### Strengths
- Fast inference speed
- Good OCR accuracy
- Low memory footprint
- Efficient for text extraction

### Limitations
- Limited reasoning capabilities
- Less detailed extraction
- Fewer supported languages

### Best Use Cases
- Quick document extraction
- High-throughput processing
- Resource-constrained environments

### Performance
- **Latency**: ~500ms (GPU), ~2s (CPU)
- **GPU Memory**: ~4GB
- **Accuracy**: ~85% on document extraction

---

## Qwen2.5-VL

### Model Information
- **Name**: Qwen2.5-VL-7B-Instruct
- **Provider**: Alibaba Cloud
- **Architecture**: Vision-Language Transformer
- **Parameters**: ~7B
- **License**: Apache 2.0

### Capabilities
- Detailed information extraction
- Complex reasoning
- Multi-turn dialogue
- Visual understanding
- Text generation

### Strengths
- Superior reasoning capabilities
- Detailed field extraction
- Better understanding of context
- Instruction-following abilities

### Limitations
- Higher memory requirements
- Slower inference speed
- More computational resources

### Best Use Cases
- Complex document analysis
- Fraud detection
- Detailed validation
- Research applications

### Performance
- **Latency**: ~2s (GPU), ~8s (CPU)
- **GPU Memory**: ~14GB
- **Accuracy**: ~92% on document extraction

---

## Model Comparison

| Aspect | Florence-2 | Qwen2.5-VL |
|--------|-----------|------------|
| Parameters | 2.3B | 7B |
| GPU Memory | 4GB | 14GB |
| Latency (GPU) | 500ms | 2s |
| Latency (CPU) | 2s | 8s |
| Extraction Accuracy | 85% | 92% |
| Reasoning | Limited | Excellent |
| OCR Quality | Good | Excellent |
| Resource Usage | Low | High |
| Best For | Speed | Accuracy |

---

## Future Models

### Planned Integrations

#### Donut
- **Provider**: NAVER
- **Architecture**: Vision Transformer + Transformer
- **Status**: Planned
- **Use Case**: Document understanding

#### InternVL
- **Provider**: Shanghai AI Lab
- **Architecture**: Vision-Language Model
- **Status**: Planned
- **Use Case**: Multimodal reasoning

#### LLaVA
- **Provider**: UW-Madison
- **Architecture**: CLIP + LLaMA
- **Status**: Planned
- **Use Case**: Visual instruction tuning

#### Pixtral
- **Provider**: Mistral AI
- **Architecture**: Multimodal Transformer
- **Status**: Planned
- **Use Case**: Image understanding

---

## Model Selection Guidelines

### Choose Florence-2 when:
- Speed is critical
- Resource constraints exist
- Simple extraction is sufficient
- High-throughput processing needed

### Choose Qwen2.5-VL when:
- Accuracy is critical
- Complex reasoning needed
- Fraud detection required
- Detailed validation necessary
- Resources are available

### Model Selection Flowchart
```
Start
  │
  ├─ Need speed? → Yes → Florence-2
  │
  ├─ Need accuracy? → Yes → Qwen2.5-VL
  │
  ├─ Resource constrained? → Yes → Florence-2
  │
  └─ Complex reasoning? → Yes → Qwen2.5-VL
```

---

## Model Fine-tuning

### Planned Support
- LoRA (Low-Rank Adaptation)
- QLoRA (Quantized LoRA)
- Full fine-tuning
- Adapter layers

### Dataset Requirements
- Document images with ground truth
- Field-level annotations
- Validation splits
- Diversity in document types

### Evaluation Metrics
- Extraction accuracy
- Field-level F1
- Latency impact
- Memory usage

---

## Model Versioning

### Current Versions
- Florence-2: v1.0 (microsoft/Florence-2-large)
- Qwen2.5-VL: v1.0 (Qwen/Qwen2.5-VL-7B-Instruct)

### Version Management
- Semantic versioning
- Model registry
- Compatibility tracking
- Migration guides

---

## References

### Florence-2
- Paper: [Florence-2: A Foundation Vision-Language Model for Universal Vision Tasks](https://arxiv.org/abs/2311.06242)
- GitHub: [microsoft/Florence-2](https://github.com/microsoft/Florence-2)
- Hugging Face: [microsoft/Florence-2-large](https://huggingface.co/microsoft/Florence-2-large)

### Qwen2.5-VL
- Paper: [Qwen-VL: A Frontier Large Vision-Language Model with Versatile Abilities](https://arxiv.org/abs/2308.12966)
- GitHub: [Qwen/Qwen-VL](https://github.com/QwenLM/Qwen-VL)
- Hugging Face: [Qwen/Qwen2.5-VL-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct)
