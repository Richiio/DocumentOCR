# Document OCR

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    REST API Layer                           │
│                   (FastAPI Server)                          │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              DocumentOCRPipeline (Orchestrator)             │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┬──────────────┐
        │            │            │              │
┌─────── ──────┐ ┌── ──────┐ ┌── ──────┐ ┌───── ──────┐
│ Image        │ │  OCR    │ │Metadata │ │ Confidence │
│Preprocessing │ │ Engine  │ │Extractor│ │Assessment  │
│(OpenCV)      │ │(Paddle) │ │(Regex)  │ │            │
└──────────────┘ └─────────┘ └─────────┘ └────────────┘
```

## Technology Stack

| Component | Technology | 
|-----------|-----------|
| **OCR Engine** | PaddleOCR (primary) + Tesseract (fallback) |
| **Image Processing** | OpenCV | 
| **Metadata Extraction** | Regex + Pattern matching |
| **Framework** | FastAPI | 
| **Validation** | Pydantic |
| **Testing** | Pytest |

## Installation

### Prerequisites
- Python 3.8+
- macOS/Linux/Windows
- 2GB RAM minimum (4GB+ recommended)

### Setup

1. **Clone repository**:
```bash
cd /Users/richiio/Desktop/DocumentOCR
```

2. **Create virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Install Tesseract**:
```bash
# macOS
brew install tesseract

# Linux
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

## Quick Start

### Single Document Processing

```python
from src.pipeline import DocumentOCRPipeline
import json

# Initialize pipeline
pipeline = DocumentOCRPipeline(use_paddle=True, use_gpu=False)

# Process a document
result = pipeline.process_document(
    "path/to/invoice.jpg",
    preprocess=True,
    extract_metadata=True,
    save_output=True,
    output_path="result.json"
)

# Access results
print(f"Status: {result['status']}")
print(f"OCR Confidence: {result['ocr_results']['confidence']}")
print(f"Extracted Fields: {result['metadata']['extracted_fields']}")
print(f"Recommendation: {result['confidence_assessment']['recommendation']}")
```

### REST API

```bash
# Start server
python -m uvicorn src.api.server:app --reload --host 0.0.0.0 --port 8000

# Health check
curl http://localhost:8000/health

# Extract from single document
curl -X POST "http://localhost:8000/extract" \
  -F "file=@invoice.jpg" \
  -F "preprocess=true" \
  -F "extract_metadata=true"

# API documentation
# Open http://localhost:8000/docs in browser
```

## Confidence Scoring

The system provides multi-level confidence assessment:

1. **OCR Confidence**: Per-text-region confidence (0.0-1.0)
2. **Field Confidence**: Based on pattern matching strength
3. **Overall Confidence**: Weighted combination

## Error Handling

### Strategy
```
Primary OCR (PaddleOCR)
    ↓ [Success] → Return results
    ↓ [Failure]
    ↓
Fallback OCR (Tesseract)
    ↓ [Success] → Return results
    ↓ [Failure]
    ↓
Return error with details
```

### Error Types
- **File errors**: Invalid path, unsupported format
- **OCR errors**: Engine failure, corrupted image
- **Processing errors**: Preprocessing failure
- **Extraction errors**: Pattern matching issues

All errors are logged and included in results for debugging.

## Directory Structure

```
DocumentOCR/
├── src/
│   ├── __init__.py
│   ├── pipeline.py              # Main orchestrator
│   ├── preprocessing/
│   │   └── image_processor.py   # OpenCV preprocessing
│   ├── ocr/
│   │   └── engine.py            # PaddleOCR + Tesseract
│   ├── extraction/
│   │   └── metadata_extractor.py # Regex-based extraction
│   └── api/
│       └── server.py            # FastAPI endpoints
├── tests/
│   └── test_pipeline.py         # Comprehensive tests
├── benchmarks/
│   └── benchmark_suite.py       # Performance benchmarks
├── sample_documents/            # Example documents
├── results/                     # Output directory
├── examples.py                  # Usage examples
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## Contributing

Improvements welcome! Key areas:
- [ ] Add support for more document types (forms, receipts)
- [ ] Add handwriting OCR support
- [ ] Multi-language benchmarking

## License

Open source - use freely in commercial projects.

## Support

For issues or questions:
1. Check [troubleshooting](#troubleshooting) section
2. Review test cases in `tests/`
3. Check examples in `examples.py`
4. Review logs for detailed error info
