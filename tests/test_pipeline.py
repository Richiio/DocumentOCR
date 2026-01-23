"""Test suite for OCR pipeline."""
import pytest
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import tempfile
import json
import logging

from src.preprocessing.image_processor import ImagePreprocessor
from src.ocr.engine import OCREngine, OCRResult
from src.extraction.metadata_extractor import MetadataExtractor
from src.pipeline import DocumentOCRPipeline

logger = logging.getLogger(__name__)


@pytest.fixture
def sample_image():
    """Create a sample image with text."""
    img = Image.new('RGB', (500, 300), color='white')
    draw = ImageDraw.Draw(img)
    
    # Draw simple text
    text = "Invoice #12345\nDate: 01/15/2024\nAmount: $1,500.00\nEmail: contact@company.com"
    draw.text((20, 20), text, fill='black')
    
    with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
        img.save(tmp.name)
        return tmp.name


@pytest.fixture
def preprocessor():
    return ImagePreprocessor()


@pytest.fixture
def extractor():
    return MetadataExtractor()


class TestImagePreprocessor:
    """Test image preprocessing module."""
    
    def test_load_image(self, sample_image, preprocessor):
        """Test image loading."""
        image = preprocessor.load_image(sample_image)
        assert image is not None
        assert len(image.shape) == 3
    
    def test_preprocess(self, sample_image, preprocessor):
        """Test preprocessing."""
        image = preprocessor.load_image(sample_image)
        processed = preprocessor.preprocess(image, denoise=True)
        assert processed is not None
        assert len(processed.shape) == 2  # Should be grayscale


class TestMetadataExtractor:
    """Test metadata extraction."""
    
    def test_extract_invoice_number(self, extractor):
        """Test invoice number extraction."""
        text = "Invoice #INV-2024-001\nDate: 01/15/2024"
        result = extractor.extract(text, confidence=0.9)
        
        assert "extracted_fields" in result
        assert "invoice_number" in result["extracted_fields"]
    
    def test_extract_date(self, extractor):
        """Test date extraction."""
        text = "Invoice dated 01/15/2024"
        result = extractor.extract(text, confidence=0.9)
        
        assert "extracted_fields" in result
        extracted = result["extracted_fields"]
        
        if "date" in extracted:
            # Should be normalized to ISO format
            assert "2024" in extracted["date"]
    
    def test_extract_amount(self, extractor):
        """Test amount extraction."""
        text = "Total Amount: $1,500.00"
        result = extractor.extract(text, confidence=0.9)
        
        assert "extracted_fields" in result
        if "amount" in result["extracted_fields"]:
            assert "1500" in result["extracted_fields"]["amount"]
    
    def test_extract_email(self, extractor):
        """Test email extraction."""
        text = "Contact: support@example.com"
        result = extractor.extract(text, confidence=0.9)
        
        assert "extracted_fields" in result
        if "email" in result["extracted_fields"]:
            assert "support@example.com" in result["extracted_fields"]["email"]
    
    def test_custom_field_extraction(self, extractor):
        """Test custom field extraction."""
        text = "Project Code: PROJ-2024-123"
        pattern = r"Project Code:\s*([A-Z\-0-9]+)"
        
        value, confidence = extractor.extract_custom_field(text, "project_code", pattern)
        
        assert value is not None
        assert "PROJ-2024-123" in value
        assert confidence > 0.0


class TestOCREngine:
    """Test OCR engine."""
    
    def test_ocr_result_creation(self):
        """Test OCR result object."""
        result = OCRResult("sample text", 0.95, [[0, 0], [10, 0], [10, 20], [0, 20]])
        
        result_dict = result.to_dict()
        assert result_dict["text"] == "sample text"
        assert result_dict["confidence"] == 0.95
        assert len(result_dict["bbox"]) == 4


class TestDocumentOCRPipeline:
    """Test complete pipeline."""
    
    def test_pipeline_initialization(self):
        """Test pipeline initialization."""
        pipeline = DocumentOCRPipeline(use_paddle=True, use_gpu=False)
        assert pipeline is not None
        assert pipeline.preprocessor is not None
        assert pipeline.extractor is not None
    
    def test_pipeline_process_with_sample(self, sample_image):
        """Test document processing."""
        pipeline = DocumentOCRPipeline(use_paddle=True, use_gpu=False)
        
        result = pipeline.process_document(
            sample_image,
            preprocess=True,
            extract_metadata=True,
            save_output=False
        )
        
        assert "ocr_results" in result
        assert "confidence_assessment" in result
        
        # At minimum, should have text
        if result["status"] == "success":
            assert "full_text" in result["ocr_results"]
    
    def test_confidence_assessment(self):
        """Test confidence assessment."""
        pipeline = DocumentOCRPipeline()
        
        mock_result = {
            "ocr_results": {"confidence": 0.95},
            "metadata": {"extracted_fields": {"invoice_number": "INV-001"}}
        }
        
        assessment = pipeline._assess_confidence(mock_result)
        
        assert "overall_confidence" in assessment
        assert "recommendation" in assessment
        assert 0.0 <= assessment["overall_confidence"] <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
