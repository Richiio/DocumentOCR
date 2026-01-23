"""Main pipeline orchestrator with error handling."""
import logging
import json
from typing import Dict, Any, Optional
from pathlib import Path
import cv2
import numpy as np
from datetime import datetime

from src.preprocessing.image_processor import ImagePreprocessor
from src.ocr.engine import OCREngine
from src.extraction.metadata_extractor import MetadataExtractor

logger = logging.getLogger(__name__)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class DocumentOCRPipeline:
    """Production-ready document OCR and metadata extraction pipeline."""
    
    def __init__(self, use_paddle: bool = True, use_gpu: bool = False):
        """
        Initialize the pipeline.
        
        Args:
            use_paddle: Use PaddleOCR (True) or Tesseract (False)
            use_gpu: Use GPU acceleration (deprecated - not supported in current PaddleOCR)
        """
        self.preprocessor = ImagePreprocessor()
        self.ocr_engine = OCREngine(use_paddle=use_paddle)
        self.extractor = MetadataExtractor()
        self.ocr_engine_used = "paddle" if use_paddle else "tesseract"

    def process_document(self, image_path: str, 
                        preprocess: bool = True,
                        extract_metadata: bool = True,
                        save_output: bool = False,
                        output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a single document (first page only).
        
        Args:
            image_path: Path to document image
            preprocess: Apply image preprocessing
            extract_metadata: Extract metadata fields
            save_output: Save results to JSON file
            output_path: Path to save JSON output
            
        Returns:
            Dictionary with OCR and metadata results
        """
        result = {
            "status": "success",
            "source_file": str(image_path),
            "processing_timestamp": datetime.now().isoformat(),
            "ocr_engine": self.ocr_engine_used,
            "ocr_results": {},
            "metadata": {},
            "errors": []
        }
        
        try:
            # Step 1: Load image
            logger.info(f"Loading image from: {image_path}")
            image = self.preprocessor.extract_first_page(image_path)
            result["image_info"] = {
                "dimensions": list(image.shape),
                "size_mb": image.nbytes / (1024 * 1024)
            }
            
            # Step 2: Preprocess image
            if preprocess:
                logger.info("Preprocessing image...")
                try:
                    processed_image = self.preprocessor.preprocess(image)
                    result["preprocessing_applied"] = True
                except Exception as e:
                    logger.warning(f"Preprocessing failed: {e}, using original image")
                    processed_image = image
                    result["preprocessing_applied"] = False
            else:
                processed_image = image
                result["preprocessing_applied"] = False
            
            # Step 3: OCR Recognition
            logger.info("Running OCR recognition...")
            try:
                full_text, ocr_confidence, ocr_results = self.ocr_engine.recognize(processed_image)
                
                result["ocr_results"] = {
                    "full_text": full_text,
                    "confidence": round(ocr_confidence, 4),
                    "num_text_regions": len(ocr_results),
                    "detailed_regions": [r.to_dict() for r in ocr_results[:100]]  # Limit to 100
                }
                
                logger.info(f"OCR successful: {len(full_text)} chars, "
                           f"confidence: {ocr_confidence:.4f}")
                
            except Exception as e:
                logger.error(f"OCR recognition failed: {e}")
                result["status"] = "ocr_failed"
                result["errors"].append(f"OCR Error: {str(e)}")
                return result
            
            # Step 4: Metadata Extraction
            if extract_metadata:
                logger.info("Extracting metadata...")
                try:
                    metadata = self.extractor.extract(full_text, ocr_confidence)
                    result["metadata"] = metadata
                    
                    logger.info(f"Extracted {len(metadata['extracted_fields'])} metadata fields")
                except Exception as e:
                    logger.error(f"Metadata extraction failed: {e}")
                    result["errors"].append(f"Metadata Extraction Error: {str(e)}")
            
            # Step 5: Confidence Assessment
            result["confidence_assessment"] = self._assess_confidence(result)
            
            # Step 6: Save output if requested
            if save_output:
                if output_path is None:
                    output_path = Path(image_path).stem + "_ocr_result.json"
                self._save_json(result, output_path)
                result["output_file"] = str(output_path)
            
            logger.info("Document processing completed successfully")
            
        except Exception as e:
            logger.error(f"Unexpected error in pipeline: {e}")
            result["status"] = "failed"
            result["errors"].append(f"Pipeline Error: {str(e)}")
        
        return result

    def process_batch(self, image_paths: list, save_outputs: bool = False,
                     output_dir: Optional[str] = None) -> Dict[str, Any]:
        """
        Process multiple documents.
        
        Args:
            image_paths: List of image file paths
            save_outputs: Save individual results to JSON
            output_dir: Directory to save results
            
        Returns:
            Dictionary with batch results and statistics
        """
        batch_result = {
            "total_documents": len(image_paths),
            "successful": 0,
            "failed": 0,
            "results": [],
            "batch_timestamp": datetime.now().isoformat(),
            "statistics": {}
        }
        
        for image_path in image_paths:
            logger.info(f"Processing {image_path}...")
            output_path = None
            
            if save_outputs and output_dir:
                Path(output_dir).mkdir(parents=True, exist_ok=True)
                output_path = Path(output_dir) / (Path(image_path).stem + "_result.json")
            
            result = self.process_document(
                image_path,
                preprocess=True,
                extract_metadata=True,
                save_output=save_outputs,
                output_path=output_path
            )
            
            batch_result["results"].append(result)
            
            if result["status"] == "success":
                batch_result["successful"] += 1
            else:
                batch_result["failed"] += 1
        
        # Calculate batch statistics
        batch_result["statistics"] = self._calculate_batch_stats(batch_result["results"])
        
        return batch_result

    @staticmethod
    def _assess_confidence(result: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall confidence in the results."""
        assessment = {
            "ocr_quality": "unknown",
            "metadata_quality": "unknown",
            "overall_confidence": 0.0,
            "recommendation": "manual_review"
        }
        
        try:
            ocr_conf = result.get("ocr_results", {}).get("confidence", 0.0)
            
            # OCR quality assessment
            if ocr_conf >= 0.9:
                assessment["ocr_quality"] = "high"
            elif ocr_conf >= 0.7:
                assessment["ocr_quality"] = "medium"
            else:
                assessment["ocr_quality"] = "low"
            
            # Metadata quality based on number of fields extracted
            field_count = len(result.get("metadata", {}).get("extracted_fields", {}))
            if field_count >= 5:
                assessment["metadata_quality"] = "high"
            elif field_count >= 2:
                assessment["metadata_quality"] = "medium"
            else:
                assessment["metadata_quality"] = "low"
            
            # Overall confidence
            overall = ocr_conf * 0.7 + (field_count / 10) * 0.3
            assessment["overall_confidence"] = round(min(1.0, overall), 4)
            
            # Recommendation
            if assessment["overall_confidence"] >= 0.85 and field_count >= 3:
                assessment["recommendation"] = "auto_accept"
            elif assessment["overall_confidence"] >= 0.7:
                assessment["recommendation"] = "auto_accept_with_review"
            
        except Exception as e:
            logger.warning(f"Confidence assessment failed: {e}")
        
        return assessment

    @staticmethod
    def _calculate_batch_stats(results: list) -> Dict[str, Any]:
        """Calculate statistics for batch processing."""
        stats = {
            "average_ocr_confidence": 0.0,
            "average_fields_extracted": 0.0,
            "confidence_distribution": {
                "high": 0,
                "medium": 0,
                "low": 0
            }
        }
        
        if not results:
            return stats
        
        ocr_confidences = []
        field_counts = []
        
        for result in results:
            if result["status"] == "success":
                ocr_conf = result.get("ocr_results", {}).get("confidence", 0.0)
                ocr_confidences.append(ocr_conf)
                
                field_count = len(result.get("metadata", {}).get("extracted_fields", {}))
                field_counts.append(field_count)
                
                # Categorize confidence
                if ocr_conf >= 0.85:
                    stats["confidence_distribution"]["high"] += 1
                elif ocr_conf >= 0.7:
                    stats["confidence_distribution"]["medium"] += 1
                else:
                    stats["confidence_distribution"]["low"] += 1
        
        if ocr_confidences:
            stats["average_ocr_confidence"] = round(np.mean(ocr_confidences), 4)
        if field_counts:
            stats["average_fields_extracted"] = round(np.mean(field_counts), 2)
        
        return stats

    @staticmethod
    def _save_json(data: Dict[str, Any], output_path: str) -> None:
        """Save results to JSON file."""
        try:
            with open(output_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            logger.info(f"Results saved to: {output_path}")
        except Exception as e:
            logger.error(f"Failed to save results: {e}")
