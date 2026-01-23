"""Benchmark utilities for accuracy and performance testing."""
import time
import json
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np
import logging

from src.pipeline import DocumentOCRPipeline

logger = logging.getLogger(__name__)


class BenchmarkSuite:
    """Run comprehensive benchmarks on OCR pipeline."""
    
    def __init__(self, pipeline: DocumentOCRPipeline = None):
        """Initialize benchmark suite."""
        self.pipeline = pipeline or DocumentOCRPipeline(use_paddle=True, use_gpu=False)
        self.results = {
            "performance": {},
            "accuracy": {},
            "reliability": {}
        }
    
    def benchmark_processing_speed(self, image_paths: List[str], 
                                   num_runs: int = 3) -> Dict[str, float]:
        """
        Benchmark processing speed.
        
        Args:
            image_paths: List of image paths to process
            num_runs: Number of iterations
            
        Returns:
            Dictionary with timing statistics
        """
        print("Running speed benchmark...")
        times = []
        
        for run in range(num_runs):
            start_time = time.time()
            
            for image_path in image_paths:
                self.pipeline.process_document(image_path, preprocess=True)
            
            elapsed = time.time() - start_time
            times.append(elapsed)
            
            avg_time = elapsed / len(image_paths)
            print(f"  Run {run + 1}: {elapsed:.2f}s total, {avg_time:.2f}s per document")
        
        stats = {
            "total_documents": len(image_paths),
            "average_time_per_document": np.mean([t / len(image_paths) for t in times]),
            "documents_per_second": len(image_paths) / np.mean(times),
            "min_time": np.min(times),
            "max_time": np.max(times),
            "std_dev": np.std(times)
        }
        
        self.results["performance"]["speed"] = {
            k: float(v) for k, v in stats.items()
        }
        
        return stats
    
    def benchmark_accuracy(self, test_cases: List[Dict]) -> Dict[str, float]:
        """
        Benchmark accuracy against ground truth.
        
        Args:
            test_cases: List of dicts with 'image_path' and 'expected_text'
            
        Returns:
            Dictionary with accuracy metrics
        """
        print("Running accuracy benchmark...")
        
        metrics = {
            "total_cases": len(test_cases),
            "successful_extractions": 0,
            "average_confidence": [],
            "character_error_rate": [],
            "word_error_rate": []
        }
        
        for i, test_case in enumerate(test_cases):
            image_path = test_case.get("image_path")
            expected_text = test_case.get("expected_text", "")
            
            if not Path(image_path).exists():
                logger.warning(f"Test image not found: {image_path}")
                continue
            
            result = self.pipeline.process_document(image_path, preprocess=True)
            
            if result["status"] == "success":
                metrics["successful_extractions"] += 1
                
                extracted_text = result["ocr_results"].get("full_text", "")
                confidence = result["ocr_results"].get("confidence", 0.0)
                
                metrics["average_confidence"].append(confidence)
                
                # Calculate character error rate
                cer = self._calculate_error_rate(extracted_text, expected_text, 
                                                 metric="character")
                metrics["character_error_rate"].append(cer)
                
                # Calculate word error rate
                wer = self._calculate_error_rate(extracted_text, expected_text,
                                                metric="word")
                metrics["word_error_rate"].append(wer)
                
                print(f"  Case {i + 1}: Confidence={confidence:.4f}, "
                     f"CER={cer:.4f}, WER={wer:.4f}")
        
        # Aggregate metrics
        aggregated = {
            "total_cases": metrics["total_cases"],
            "successful_extractions": metrics["successful_extractions"],
            "success_rate": metrics["successful_extractions"] / metrics["total_cases"],
            "average_confidence": np.mean(metrics["average_confidence"]),
            "average_character_error_rate": np.mean(metrics["character_error_rate"]),
            "average_word_error_rate": np.mean(metrics["word_error_rate"])
        }
        
        self.results["accuracy"] = {
            k: float(v) if isinstance(v, np.ndarray) else v 
            for k, v in aggregated.items()
        }
        
        return aggregated
    
    def benchmark_metadata_extraction(self, test_cases: List[Dict]) -> Dict[str, any]:
        """
        Benchmark metadata extraction accuracy.
        
        Args:
            test_cases: List of dicts with 'image_path' and 'expected_fields'
            
        Returns:
            Dictionary with extraction metrics
        """
        print("Running metadata extraction benchmark...")
        
        metrics = {
            "total_cases": len(test_cases),
            "correct_extractions": 0,
            "partial_extractions": 0,
            "field_accuracies": {},
            "average_field_confidence": 0.0
        }
        
        for i, test_case in enumerate(test_cases):
            image_path = test_case.get("image_path")
            expected_fields = test_case.get("expected_fields", {})
            
            if not Path(image_path).exists():
                continue
            
            result = self.pipeline.process_document(image_path, preprocess=True)
            
            if result["status"] == "success":
                extracted = result["metadata"].get("extracted_fields", {})
                
                # Check which fields were correctly extracted
                correct = 0
                for field, expected_value in expected_fields.items():
                    if field in extracted:
                        # Simple exact match (in production, use fuzzy matching)
                        if str(extracted[field]).lower() == str(expected_value).lower():
                            correct += 1
                            if field not in metrics["field_accuracies"]:
                                metrics["field_accuracies"][field] = []
                            metrics["field_accuracies"][field].append(1)
                        else:
                            if field not in metrics["field_accuracies"]:
                                metrics["field_accuracies"][field] = []
                            metrics["field_accuracies"][field].append(0)
                
                if correct == len(expected_fields):
                    metrics["correct_extractions"] += 1
                elif correct > 0:
                    metrics["partial_extractions"] += 1
                
                print(f"  Case {i + 1}: {correct}/{len(expected_fields)} fields correct")
        
        # Calculate field-level accuracies
        field_accuracies = {}
        for field, results_list in metrics["field_accuracies"].items():
            accuracy = np.mean(results_list) if results_list else 0.0
            field_accuracies[field] = float(accuracy)
        
        aggregated = {
            "total_cases": metrics["total_cases"],
            "correct_extractions": metrics["correct_extractions"],
            "partial_extractions": metrics["partial_extractions"],
            "full_extraction_rate": metrics["correct_extractions"] / metrics["total_cases"],
            "field_accuracies": field_accuracies,
            "average_field_accuracy": float(np.mean(list(field_accuracies.values())))
        }
        
        self.results["reliability"] = aggregated
        return aggregated
    
    def benchmark_error_recovery(self, image_paths: List[str]) -> Dict[str, any]:
        """
        Test error handling and recovery.
        
        Args:
            image_paths: List of image paths
            
        Returns:
            Dictionary with error handling metrics
        """
        print("Running error recovery benchmark...")
        
        metrics = {
            "total_files": len(image_paths),
            "successful": 0,
            "failed": 0,
            "error_types": {}
        }
        
        for image_path in image_paths:
            try:
                result = self.pipeline.process_document(image_path, preprocess=True)
                
                if result["status"] == "success":
                    metrics["successful"] += 1
                else:
                    metrics["failed"] += 1
                    errors = result.get("errors", [])
                    for error in errors:
                        error_type = error.split(":")[0]
                        metrics["error_types"][error_type] = \
                            metrics["error_types"].get(error_type, 0) + 1
            
            except Exception as e:
                metrics["failed"] += 1
                error_type = type(e).__name__
                metrics["error_types"][error_type] = \
                    metrics["error_types"].get(error_type, 0) + 1
        
        aggregated = {
            "total_files": metrics["total_files"],
            "successful": metrics["successful"],
            "failed": metrics["failed"],
            "success_rate": metrics["successful"] / metrics["total_files"],
            "error_types": metrics["error_types"]
        }
        
        self.results["reliability"]["error_recovery"] = aggregated
        return aggregated
    
    @staticmethod
    def _calculate_error_rate(extracted: str, expected: str, 
                             metric: str = "word") -> float:
        """
        Calculate Character Error Rate (CER) or Word Error Rate (WER).
        
        Uses Levenshtein distance.
        """
        from difflib import SequenceMatcher
        
        if metric == "word":
            extracted_tokens = extracted.lower().split()
            expected_tokens = expected.lower().split()
        else:  # character
            extracted_tokens = list(extracted.lower())
            expected_tokens = list(expected.lower())
        
        if not expected_tokens:
            return 0.0
        
        matcher = SequenceMatcher(None, extracted_tokens, expected_tokens)
        matches = matcher.matching_blocks()
        
        matched = sum(m.size for m in matches)
        total = len(expected_tokens)
        
        return 1.0 - (matched / total) if total > 0 else 0.0
    
    def save_results(self, output_path: str = "benchmarks/results.json") -> None:
        """Save benchmark results to JSON."""
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(self.results, f, indent=2)
        
        logger.info(f"Benchmark results saved to {output_path}")
    
    def print_summary(self) -> None:
        """Print summary of all benchmark results."""
        print("\n" + "=" * 60)
        print("BENCHMARK SUMMARY")
        print("=" * 60)
        
        if self.results["performance"]:
            print("\nPERFORMANCE METRICS:")
            for test_name, metrics in self.results["performance"].items():
                print(f"  {test_name}:")
                for key, value in metrics.items():
                    print(f"    {key}: {value:.4f}")
        
        if self.results["accuracy"]:
            print("\nACCURACY METRICS:")
            for key, value in self.results["accuracy"].items():
                if isinstance(value, (int, float)):
                    print(f"  {key}: {value:.4f}")
        
        if self.results["reliability"]:
            print("\nRELIABILITY METRICS:")
            for key, value in self.results["reliability"].items():
                if isinstance(value, (int, float)):
                    print(f"  {key}: {value:.4f}")
                elif isinstance(value, dict):
                    print(f"  {key}:")
                    for subkey, subvalue in value.items():
                        if isinstance(subvalue, (int, float)):
                            print(f"    {subkey}: {subvalue:.4f}")


if __name__ == "__main__":
    # Example usage
    suite = BenchmarkSuite()
    
    # Create test data directory
    Path("benchmarks").mkdir(exist_ok=True)
    
    # Run benchmarks (examples paths)
    print("Note: Replace with actual test image paths for real benchmarks")
    
    suite.save_results("benchmarks/results.json")
    suite.print_summary()
