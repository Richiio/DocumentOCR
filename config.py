"""Configuration and constants for the OCR pipeline."""
import os
from pathlib import Path

# Project settings
PROJECT_NAME = "Document OCR Pipeline"
VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# Paths
BASE_DIR = Path(__file__).parent
SAMPLE_DOCS_DIR = BASE_DIR / "sample_documents"
RESULTS_DIR = BASE_DIR / "results"
BENCHMARKS_DIR = BASE_DIR / "benchmarks"

# Create directories if they don't exist
SAMPLE_DOCS_DIR.mkdir(exist_ok=True)
RESULTS_DIR.mkdir(exist_ok=True)
BENCHMARKS_DIR.mkdir(exist_ok=True)

# OCR Settings
OCR_ENGINE = "paddle"  # "paddle" or "tesseract"
USE_GPU = False  # Set to True for NVIDIA GPU support
OCR_TIMEOUT = 60  # seconds
OCR_BATCH_SIZE = 10

# Image Processing
MAX_IMAGE_SIZE = 3000  # pixels
MIN_IMAGE_QUALITY = 70  # 0-100
PREPROCESSING_DENOISE = True
PREPROCESSING_UPSCALE = True
PREPROCESSING_DESKEW = True

# Metadata Extraction
DEFAULT_CONFIDENCE_THRESHOLD = 0.5
FIELD_CONFIDENCE_THRESHOLD = 0.3
ENABLE_FUZZY_MATCHING = True
FUZZY_MATCH_RATIO = 0.85

# API Settings
API_HOST = "0.0.0.0"
API_PORT = 8000
API_MAX_UPLOAD_SIZE = 50 * 1024 * 1024  # 50 MB
API_REQUEST_TIMEOUT = 120  # seconds
API_WORKERS = 4

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = BASE_DIR / "ocr_pipeline.log"

# Performance
BATCH_PROCESSING_SIZE = 5
THREAD_POOL_SIZE = 4
ENABLE_CACHING = True
CACHE_TTL = 3600  # seconds

# Confidence Assessment Thresholds
CONFIDENCE_HIGH_THRESHOLD = 0.85
CONFIDENCE_MEDIUM_THRESHOLD = 0.70
CONFIDENCE_LOW_THRESHOLD = 0.0

# Field-specific configurations
SUPPORTED_FIELDS = {
    "invoice_number": {
        "patterns": [
            r"(?:Invoice|INV)\s*#?\s*[:=]?\s*([A-Z0-9\-]+)",
            r"(?:Invoice\s+Number)[:\s]+([A-Z0-9\-]+)",
        ],
        "required": False,
        "fuzzy_match": False
    },
    "date": {
        "patterns": [
            r"(?:Date|Dated)[\s:]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
        ],
        "required": False,
        "fuzzy_match": False,
        "normalize": "date"
    },
    "amount": {
        "patterns": [
            r"(?:Total|Amount|Price|Cost)[\s:]*\$?\s*([\d,]+\.?\d{0,2})",
            r"\$\s*([\d,]+\.?\d{0,2})",
        ],
        "required": False,
        "fuzzy_match": False,
        "normalize": "amount"
    },
    "email": {
        "patterns": [
            r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
        ],
        "required": False,
        "fuzzy_match": False
    },
    "phone": {
        "patterns": [
            r"(?:\+?1?)[-.]?(?:\(?\d{3}\)?[-.]?)?\d{3}[-.]?\d{4}",
            r"(?:\+\d{1,3}[-.\s]?)?\d{2,4}[-.\s]?\d{2,4}[-.\s]?\d{2,9}"
        ],
        "required": False,
        "fuzzy_match": False
    },
}

# Supported document types
SUPPORTED_FORMATS = {
    "image": [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"],
    "document": [".pdf"],
}

# Error handling
MAX_RETRIES = 2
RETRY_DELAY = 1  # seconds
ENABLE_FALLBACK_OCR = True

# Export all settings
__all__ = [
    "PROJECT_NAME",
    "VERSION",
    "DEBUG",
    "BASE_DIR",
    "SAMPLE_DOCS_DIR",
    "RESULTS_DIR",
    "BENCHMARKS_DIR",
    "OCR_ENGINE",
    "USE_GPU",
    "OCR_TIMEOUT",
    "OCR_BATCH_SIZE",
    "MAX_IMAGE_SIZE",
    "MIN_IMAGE_QUALITY",
    "PREPROCESSING_DENOISE",
    "PREPROCESSING_UPSCALE",
    "PREPROCESSING_DESKEW",
    "DEFAULT_CONFIDENCE_THRESHOLD",
    "FIELD_CONFIDENCE_THRESHOLD",
    "ENABLE_FUZZY_MATCHING",
    "FUZZY_MATCH_RATIO",
    "API_HOST",
    "API_PORT",
    "API_MAX_UPLOAD_SIZE",
    "API_REQUEST_TIMEOUT",
    "API_WORKERS",
    "LOG_LEVEL",
    "LOG_FORMAT",
    "LOG_FILE",
    "BATCH_PROCESSING_SIZE",
    "THREAD_POOL_SIZE",
    "ENABLE_CACHING",
    "CACHE_TTL",
    "CONFIDENCE_HIGH_THRESHOLD",
    "CONFIDENCE_MEDIUM_THRESHOLD",
    "SUPPORTED_FIELDS",
    "SUPPORTED_FORMATS",
    "MAX_RETRIES",
    "RETRY_DELAY",
    "ENABLE_FALLBACK_OCR",
]
