"""Main entry point for the OCR pipeline."""
import sys
import argparse
import logging
from pathlib import Path

from src.pipeline import DocumentOCRPipeline
from config import LOG_LEVEL, LOG_FORMAT, LOG_FILE

# Configure logging
logging.basicConfig(
    level=LOG_LEVEL,
    format=LOG_FORMAT,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Document OCR and Metadata Extraction Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process single document
  python main.py --image invoice.jpg --save-output

  # Process batch
  python main.py --batch folder/ --output-dir results/

  # Process with custom settings
  python main.py --image doc.jpg --no-preprocess --no-metadata

  # Start API server
  python -m uvicorn src.api.server:app --reload
        """
    )
    
    parser.add_argument("--image", "-i", help="Path to image file")
    parser.add_argument("--batch", "-b", help="Path to directory with images")
    parser.add_argument("--output-dir", "-o", default="results/",
                       help="Output directory for results (default: results/)")
    parser.add_argument("--save-output", "-s", action="store_true",
                       help="Save output to JSON file")
    parser.add_argument("--no-preprocess", action="store_true",
                       help="Skip image preprocessing")
    parser.add_argument("--no-metadata", action="store_true",
                       help="Skip metadata extraction")
    parser.add_argument("--gpu", action="store_true",
                       help="Use GPU acceleration (if available)")
    parser.add_argument("--engine", choices=["paddle", "tesseract"], 
                       default="paddle", help="OCR engine to use")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose output")
    
    args = parser.parse_args()
    
    # Validate arguments
    if not args.image and not args.batch:
        parser.print_help()
        logger.error("Either --image or --batch must be specified")
        sys.exit(1)
    
    # Initialize pipeline
    logger.info(f"Initializing pipeline with engine: {args.engine}")
    pipeline = DocumentOCRPipeline(
        use_paddle=(args.engine == "paddle"),
        use_gpu=args.gpu
    )
    
    # Process single image
    if args.image:
        if not Path(args.image).exists():
            logger.error(f"Image file not found: {args.image}")
            sys.exit(1)
        
        logger.info(f"Processing image: {args.image}")
        
        output_path = None
        if args.save_output:
            output_dir = Path(args.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{Path(args.image).stem}_result.json"
        
        result = pipeline.process_document(
            args.image,
            preprocess=not args.no_preprocess,
            extract_metadata=not args.no_metadata,
            save_output=args.save_output,
            output_path=output_path
        )
        
        # Print results
        print("\n" + "=" * 60)
        print("PROCESSING RESULT")
        print("=" * 60)
        print(f"Status: {result['status']}")
        print(f"OCR Confidence: {result['ocr_results'].get('confidence', 'N/A'):.4f}")
        print(f"Extracted Text: {result['ocr_results'].get('full_text', '')[:100]}...")
        print(f"\nExtracted Metadata:")
        for field, value in result['metadata'].get('extracted_fields', {}).items():
            confidence = result['metadata'].get('field_confidences', {}).get(field, 0)
            print(f"  {field}: {value} (confidence: {confidence:.4f})")
        
        print(f"\nConfidence Assessment:")
        assessment = result['confidence_assessment']
        print(f"  OCR Quality: {assessment['ocr_quality']}")
        print(f"  Metadata Quality: {assessment['metadata_quality']}")
        print(f"  Overall Confidence: {assessment['overall_confidence']:.4f}")
        print(f"  Recommendation: {assessment['recommendation']}")
        
        if args.save_output:
            print(f"\nResults saved to: {output_path}")
    
    # Process batch
    elif args.batch:
        batch_dir = Path(args.batch)
        if not batch_dir.exists():
            logger.error(f"Directory not found: {args.batch}")
            sys.exit(1)
        
        # Find all images
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp']
        image_files = []
        for ext in image_extensions:
            image_files.extend(batch_dir.glob(f"**/*{ext}"))
            image_files.extend(batch_dir.glob(f"**/*{ext.upper()}"))
        
        if not image_files:
            logger.error(f"No images found in: {args.batch}")
            sys.exit(1)
        
        logger.info(f"Found {len(image_files)} images to process")
        
        # Process batch
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        batch_result = pipeline.process_batch(
            [str(f) for f in image_files],
            save_outputs=args.save_output,
            output_dir=str(output_dir)
        )
        
        # Print batch results
        print("\n" + "=" * 60)
        print("BATCH PROCESSING RESULT")
        print("=" * 60)
        print(f"Total Documents: {batch_result['total_documents']}")
        print(f"Successful: {batch_result['successful']}")
        print(f"Failed: {batch_result['failed']}")
        print(f"Success Rate: {batch_result['successful']/batch_result['total_documents']*100:.1f}%")
        
        print(f"\nStatistics:")
        stats = batch_result['statistics']
        print(f"  Average OCR Confidence: {stats['average_ocr_confidence']:.4f}")
        print(f"  Average Fields Extracted: {stats['average_fields_extracted']:.2f}")
        print(f"  Confidence Distribution:")
        print(f"    High: {stats['confidence_distribution']['high']}")
        print(f"    Medium: {stats['confidence_distribution']['medium']}")
        print(f"    Low: {stats['confidence_distribution']['low']}")
        
        if args.save_output:
            print(f"\nResults saved to: {output_dir}")
    
    print("\n" + "=" * 60)
    logger.info("Processing completed successfully")


if __name__ == "__main__":
    main()
