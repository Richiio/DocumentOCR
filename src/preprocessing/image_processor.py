import cv2
import numpy as np
from typing import Tuple
from pathlib import Path
import tempfile


class ImagePreprocessor:
    """Handles image preprocessing for optimal OCR."""

    @staticmethod
    def load_image(image_path: str) -> np.ndarray:
        """Load image from file. Handles both images and PDFs."""
        file_ext = Path(image_path).suffix.lower()

        if file_ext == '.pdf':
            # Convert PDF to image
            try:
                from pdf2image import convert_from_path
                images = convert_from_path(image_path, first_page=1, last_page=1)
                if not images:
                    raise ValueError(f"Could not extract first page from PDF: {image_path}")
                # Convert PIL image to numpy array
                img = np.array(images[0])
                # Convert RGB to BGR for OpenCV
                img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
            except ImportError as e:
                raise ValueError(f"pdf2image library not available. Please install with: pip install pdf2image\n"
                               f"Also ensure poppler is installed: brew install poppler\n"
                               f"Cannot process PDF: {image_path}")
            except Exception as e:
                raise ValueError(f"Failed to process PDF {image_path}: {str(e)}\n"
                               f"Make sure poppler is installed: brew install poppler")
        else:
            # Load regular image file
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Could not load image: {image_path}")

        return img

    @staticmethod
    def preprocess(image: np.ndarray, denoise: bool = True, 
                   auto_rotate: bool = True) -> np.ndarray:
        """
        Preprocess image for OCR.
        
        Args:
            image: Input image
            denoise: Apply denoising filter
            auto_rotate: Attempt to correct rotation
            
        Returns:
            Preprocessed image
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image

        # Denoise if requested
        if denoise:
            gray = cv2.fastNlMeansDenoising(gray, h=10, templateWindowSize=7, searchWindowSize=21)

        # Increase contrast (CLAHE - Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)

        # Sharpen
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        gray = cv2.filter2D(gray, -1, kernel)

        # Upscale if too small (OCR performs better on larger images)
        height, width = gray.shape
        if width < 500:
            scale_factor = max(1.5, 500 / width)
            gray = cv2.resize(gray, None, fx=scale_factor, fy=scale_factor, 
                            interpolation=cv2.INTER_CUBIC)

        # Threshold to binary for better text detection
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        return binary

    @staticmethod
    def extract_first_page(image_path: str) -> np.ndarray:
        """
        Extract first page from document image.
        For PDFs, only first page is loaded. For regular images, returns the image.
        """
        image = ImagePreprocessor.load_image(image_path)
        return image

    @staticmethod
    def deskew(image: np.ndarray) -> np.ndarray:
        """Attempt to correct image skew."""
        # Detect edges
        edges = cv2.Canny(image, 100, 200)
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)
        
        if lines is None:
            return image

        angles = []
        for line in lines[:50]:  
            rho, theta = line[0]
            angle = np.degrees(theta) - 90
            angles.append(angle)

        if not angles:
            return image

        median_angle = np.median(angles)
        
        # Only rotate if angle is significant
        if abs(median_angle) > 1:
            h, w = image.shape[:2]
            center = (w // 2, h // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, median_angle, 1.0)
            rotated = cv2.warpAffine(image, rotation_matrix, (w, h), 
                                    borderMode=cv2.BORDER_REFLECT)
            return rotated

        return image
