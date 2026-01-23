"""Example usage of the OCR pipeline."""
import json
from pathlib import Path
from src.pipeline import DocumentOCRPipeline


def example_single_document():
    """Example: Process a single document."""
    print("=" * 60)
    print("Example 1: Single Document Processing")
    print("=" * 60)
    
    # Initialize pipeline
    pipeline = DocumentOCRPipeline(use_paddle=True, use_gpu=False)
    
    # Process a document (replace with actual image path)
    image_path = "sample_documents/invoice.jpg"
    
    if Path(image_path).exists():
        result = pipeline.process_document(
            image_path,
            preprocess=True,
            extract_metadata=True,
            save_output=True,
            output_path="results/invoice_result.json"
        )
        
        # Print results
        print(f"\nStatus: {result['status']}")
        print(f"OCR Confidence: {result['ocr_results'].get('confidence', 'N/A')}")
        print(f"Text Length: {len(result['ocr_results'].get('full_text', ''))}")
        print(f"\nExtracted Metadata:")
        for field, value in result['metadata'].get('extracted_fields', {}).items():
            print(f"  {field}: {value}")
        
        print(f"\nConfidence Assessment:")
        assessment = result['confidence_assessment']
        print(f"  Overall Confidence: {assessment['overall_confidence']}")
        print(f"  Recommendation: {assessment['recommendation']}")
    else:
        print(f"Image not found: {image_path}")


def example_batch_processing():
    """Example: Process multiple documents."""
    print("\n" + "=" * 60)
    print("Example 2: Batch Processing")
    print("=" * 60)
    
    pipeline = DocumentOCRPipeline(use_paddle=True, use_gpu=False)
    
    # Get all images in sample_documents directory
    image_dir = Path("sample_documents")
    image_files = list(image_dir.glob("*.jpg")) + list(image_dir.glob("*.png"))
    
    if image_files:
        print(f"\nProcessing {len(image_files)} documents...")
        
        batch_result = pipeline.process_batch(
            [str(f) for f in image_files[:5]],  # Process first 5
            save_outputs=True,
            output_dir="results/batch"
        )
        
        print(f"\nBatch Results:")
        print(f"  Total: {batch_result['total_documents']}")
        print(f"  Successful: {batch_result['successful']}")
        print(f"  Failed: {batch_result['failed']}")
        
        print(f"\nBatch Statistics:")
        stats = batch_result['statistics']
        print(f"  Average OCR Confidence: {stats['average_ocr_confidence']}")
        print(f"  Average Fields Extracted: {stats['average_fields_extracted']}")
        print(f"  High Confidence: {stats['confidence_distribution']['high']}")
        print(f"  Medium Confidence: {stats['confidence_distribution']['medium']}")
        print(f"  Low Confidence: {stats['confidence_distribution']['low']}")
    else:
        print("No images found in sample_documents directory")


def example_custom_extraction():
    """Example: Custom metadata field extraction."""
    print("\n" + "=" * 60)
    print("Example 3: Custom Field Extraction")
    print("=" * 60)
    
    from src.extraction.metadata_extractor import MetadataExtractor
    
    extractor = MetadataExtractor()
    
    sample_text = """
    INVOICE DETAILS
    
    Invoice Number: INV-2024-001234
    Date: January 15, 2024
    Amount Due: $2,500.00
    
    Bill To:
    John Smith
    john.smith@company.com
    Phone: +1-555-123-4567
    
    Address:
    123 Main Street
    New York, NY 10001
    
    Tax ID: 12-3456789
    """
    
    # Standard extraction
    result = extractor.extract(sample_text, confidence=0.85)
    
    print(f"\nStandard Extraction:")
    print(json.dumps(result['extracted_fields'], indent=2))
    
    # Custom field extraction
    print(f"\nCustom Field Extraction:")
    
    custom_patterns = {
        "project_code": r"Project[#:\s]+([A-Z0-9\-]+)",
        "po_number": r"PO[#:\s]+([A-Z0-9\-]+)",
    }
    
    for field_name, pattern in custom_patterns.items():
        value, confidence = extractor.extract_custom_field(
            sample_text, field_name, pattern
        )
        if value:
            print(f"  {field_name}: {value} (confidence: {confidence:.2f})")
        else:
            print(f"  {field_name}: Not found")


def example_api_integration():
    """Example: How to use the REST API."""
    print("\n" + "=" * 60)
    print("Example 4: REST API Integration")
    print("=" * 60)
    
    print("""
To use the REST API:

1. Start the server:
   python -m uvicorn src.api.server:app --reload --host 0.0.0.0 --port 8000

2. Health check:
   curl http://localhost:8000/health

3. Extract from single document:
   curl -X POST "http://localhost:8000/extract" \\
     -F "file=@invoice.jpg" \\
     -F "preprocess=true" \\
     -F "extract_metadata=true"

4. Batch extraction:
   curl -X POST "http://localhost:8000/extract-batch" \\
     -F "files=@invoice1.jpg" \\
     -F "files=@invoice2.jpg" \\
     -F "files=@invoice3.jpg"

5. Get configuration:
   curl http://localhost:8000/config

API Documentation available at:
   http://localhost:8000/docs
   """)


if __name__ == "__main__":
    # Create results directory
    Path("results").mkdir(exist_ok=True)
    Path("results/batch").mkdir(exist_ok=True)
    
    # Run examples
    example_single_document()
    example_batch_processing()
    example_custom_extraction()
    example_api_integration()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
