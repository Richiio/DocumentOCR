import logging
from typing import List, Dict, Tuple, Optional
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class OCRResult:
    """Container for OCR results."""
    
    def __init__(self, text: str, confidence: float, bbox: List[Tuple[float, float]] = None):
        self.text = text
        self.confidence = confidence
        self.bbox = bbox or []

    def to_dict(self) -> Dict:
        return {
            "text": self.text,
            "confidence": round(self.confidence, 4),
            "bbox": self.bbox
        }


class OCREngine:
    """Main OCR engine with PaddleOCR primary and Tesseract fallback."""
    
    def __init__(self, use_paddle: bool = True):
        """
        Initialize OCR engine.
        
        Args:
            use_paddle: Use PaddleOCR (True) or Tesseract (False)
        """
        self.use_paddle = use_paddle
        self.paddle_ocr = None
        self.fallback_tried = False
        
        if use_paddle:
            try:
                from paddleocr import PaddleOCR
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=True,
                    lang='en'
                )
                logger.info("PaddleOCR initialized successfully")
            except ImportError:
                logger.error("PaddleOCR not available, will fall back to Tesseract")
                self.paddle_ocr = None
        
        # Tesseract fallback
        self.pytesseract = None
        try:
            import pytesseract
            self.pytesseract = pytesseract
            logger.info("Tesseract is available as fallback")
        except ImportError:
            logger.warning("Tesseract not available")

    def recognize(self, image: np.ndarray) -> Tuple[str, float, List[OCRResult]]:
        """
        Recognize text in image.
        
        Args:
            image: Input image (numpy array)
            
        Returns:
            Tuple of (full_text, average_confidence, list_of_ocr_results)
        """
        if self.paddle_ocr is not None:
            try:
                return self._recognize_paddle(image)
            except Exception as e:
                logger.error(f"PaddleOCR failed: {e}, attempting fallback")
                if self.pytesseract and not self.fallback_tried:
                    self.fallback_tried = True
                    try:
                        return self._recognize_tesseract(image)
                    except Exception as e2:
                        logger.error(f"Tesseract also failed: {e2}")
                        return "", 0.0, []
        
        if self.pytesseract:
            return self._recognize_tesseract(image)
        
        raise RuntimeError("No OCR engine available")

    def _recognize_paddle(self, image: np.ndarray) -> Tuple[str, float, List[OCRResult]]:
        """Use PaddleOCR for recognition."""
        # PaddleOCR expects BGR format
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        
        # Call ocr without cls parameter (not supported in all versions)
        try:
            results = self.paddle_ocr.ocr(image, cls=True)
        except TypeError:
            # Fallback for versions that don't support cls parameter
            results = self.paddle_ocr.ocr(image)
        
        ocr_results = []
        all_text = []
        confidences = []
        
        if results and len(results) > 0:
            for line in results[0]:
                bbox = line[0]
                text = line[1][0]
                confidence = line[1][1]
                
                ocr_results.append(OCRResult(text, confidence, bbox))
                all_text.append(text)
                confidences.append(confidence)
        
        full_text = " ".join(all_text)
        avg_confidence = np.mean(confidences) if confidences else 0.0
        
        logger.info(f"PaddleOCR: Extracted {len(ocr_results)} text regions, "
                   f"avg confidence: {avg_confidence:.4f}")
        
        return full_text, avg_confidence, ocr_results

    def _recognize_tesseract(self, image: np.ndarray) -> Tuple[str, float, List[OCRResult]]:
        """Use Tesseract for recognition (fallback)."""
        if self.pytesseract is None:
            raise RuntimeError("Tesseract not available")
        
        # Convert to RGB for pytesseract
        if len(image.shape) == 2:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        else:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Get detailed results
        data = self.pytesseract.image_to_data(image_rgb, output_type='dict')
        
        ocr_results = []
        all_text = []
        confidences = []
        
        for i in range(len(data['text'])):
            text = data['text'][i].strip()
            if text:
                confidence = int(data['conf'][i]) / 100.0
                bbox = [[data['left'][i], data['top'][i]], 
                       [data['left'][i] + data['width'][i], data['top'][i]],
                       [data['left'][i] + data['width'][i], data['top'][i] + data['height'][i]],
                       [data['left'][i], data['top'][i] + data['height'][i]]]
                
                ocr_results.append(OCRResult(text, confidence, bbox))
                all_text.append(text)
                confidences.append(confidence)
        
        full_text = " ".join(all_text)
        avg_confidence = np.mean(confidences) if confidences else 0.0
        
        logger.info(f"Tesseract: Extracted {len(ocr_results)} text regions, "
                   f"avg confidence: {avg_confidence:.4f}")
        
        return full_text, avg_confidence, ocr_results

    def batch_recognize(self, images: List[np.ndarray]) -> List[Tuple[str, float, List[OCRResult]]]:
        """Process multiple images."""
        results = []
        for img in images:
            results.append(self.recognize(img))
        return results
