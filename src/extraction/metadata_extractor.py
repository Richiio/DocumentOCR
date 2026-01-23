"""Metadata extraction using regex and pattern matching."""
import re
import logging
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)


class MetadataExtractor:
    """Extract metadata fields from OCR text."""
    
    # Regex patterns for common document fields
    PATTERNS = {
        "invoice_number": [
            r"(?:Invoice|INV)\s*#?\s*[:=]?\s*([A-Z0-9\-]+)",
            r"(?:Invoice\s+Number)[:\s]+([A-Z0-9\-]+)",
        ],
        "date": [
            r"(?:Date|Dated)[\s:]*(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
            r"(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
        ],
        "email": [
            r"(?:[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"
        ],
        "phone": [
            r"(?:\+?1?)[-.]?(?:\(?\d{3}\)?[-.]?)?\d{3}[-.]?\d{4}",
            r"(?:\+\d{1,3}[-.\s]?)?\d{2,4}[-.\s]?\d{2,4}[-.\s]?\d{2,9}"
        ],
        "amount": [
            r"(?:Total|Amount|Price|Cost)[\s:]*\$?\s*([\d,]+\.?\d{0,2})",
            r"\$\s*([\d,]+\.?\d{0,2})",
        ],
        "company_name": [
            r"(?:Company|From|Billed By)[\s:]*([A-Z][A-Za-z0-9\s\&\.\,]+?)(?:\n|$)",
        ],
        "customer_name": [
            r"(?:Bill To|Customer|To)[:\s]+([A-Z][A-Za-z\s]+?)(?:\n|Date)",
        ],
        "address": [
            r"(\d+\s+(?:[A-Za-z]+\s+)*(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Boulevard|Blvd))",
        ],
        "zip_code": [
            r"(?:ZIP|Postal Code|Post Code)[\s:]*([A-Z0-9\-\s]{5,})",
            r"\b([A-Z]{2}\s\d{5}(?:[-\s]?\d{4})?)\b",  # US Zip format
        ],
        "tax_id": [
            r"(?:Tax ID|TIN|SSN|EIN)[\s:]*([0-9\-]{9,})",
        ],
    }

    def __init__(self, custom_patterns: Optional[Dict[str, List[str]]] = None):
        """
        Initialize extractor with optional custom patterns.
        
        Args:
            custom_patterns: Dictionary of custom regex patterns by field name
        """
        self.patterns = self.PATTERNS.copy()
        if custom_patterns:
            self.patterns.update(custom_patterns)
        
        # Compile all regex patterns for performance
        self.compiled_patterns = {}
        for field, patterns_list in self.patterns.items():
            self.compiled_patterns[field] = [
                re.compile(p, re.IGNORECASE | re.MULTILINE) 
                for p in patterns_list
            ]

    def extract(self, text: str, confidence: float = 0.0) -> Dict[str, Any]:
        """
        Extract metadata fields from text.
        
        Args:
            text: OCR extracted text
            confidence: OCR confidence score
            
        Returns:
            Dictionary with extracted fields and confidence scores
        """
        result = {
            "extracted_fields": {},
            "extraction_confidence": confidence,
            "field_confidences": {},
            "raw_text": text[:500],  # Store first 500 chars of raw text
            "extraction_timestamp": datetime.now().isoformat(),
        }
        
        for field, patterns in self.compiled_patterns.items():
            matches = []
            for pattern in patterns:
                found = pattern.findall(text)
                matches.extend(found)
            
            if matches:
                # Take first match and clean it
                value = matches[0].strip()
                
                # Field-specific cleaning
                if field == "amount":
                    value = self._clean_amount(value)
                elif field == "date":
                    value = self._normalize_date(value)
                elif field == "phone":
                    value = self._clean_phone(value)
                elif field == "email":
                    value = value.lower()
                
                # Calculate field confidence (higher if multiple patterns matched)
                field_confidence = min(1.0, len(matches) * 0.5 + confidence)
                
                result["extracted_fields"][field] = value
                result["field_confidences"][field] = round(field_confidence, 4)
                
                logger.debug(f"Extracted {field}: {value} (confidence: {field_confidence:.4f})")
        
        return result

    @staticmethod
    def _clean_amount(value: str) -> str:
        """Clean currency amount."""
        # Remove common currency symbols and whitespace
        value = re.sub(r'[\$€£¥\s]', '', value)
        # Normalize to US format (remove other currency formatting)
        value = re.sub(r',', '', value)  # Remove commas
        try:
            return str(float(value))
        except ValueError:
            return value

    @staticmethod
    def _normalize_date(value: str) -> str:
        """Normalize date to ISO format."""
        # Try common date formats
        formats = [
            "%m/%d/%Y", "%m-%d-%Y",
            "%d/%m/%Y", "%d-%m-%Y",
            "%Y/%m/%d", "%Y-%m-%d",
            "%m/%d/%y", "%d/%m/%y",
        ]
        
        for fmt in formats:
            try:
                parsed = datetime.strptime(value.strip(), fmt)
                return parsed.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        return value  # Return as-is if no format matches

    @staticmethod
    def _clean_phone(value: str) -> str:
        """Normalize phone number."""
        # Remove non-digit characters except leading +
        digits = re.sub(r'[^\d\+]', '', value)
        return digits

    def extract_custom_field(self, text: str, field_name: str, 
                            pattern: str) -> Tuple[Optional[str], float]:
        """
        Extract a custom field using provided regex pattern.
        
        Args:
            text: Input text
            field_name: Field identifier
            pattern: Regex pattern
            
        Returns:
            Tuple of (extracted_value, confidence)
        """
        try:
            regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            matches = regex.findall(text)
            
            if matches:
                value = matches[0].strip() if isinstance(matches[0], str) else str(matches[0])
                confidence = min(1.0, len(matches) * 0.3)
                logger.debug(f"Custom field {field_name}: {value}")
                return value, confidence
            
            return None, 0.0
        except re.error as e:
            logger.error(f"Invalid regex pattern for {field_name}: {e}")
            return None, 0.0

    def batch_extract(self, texts: List[str], 
                     confidences: List[float]) -> List[Dict[str, Any]]:
        """Extract metadata from multiple texts."""
        results = []
        for text, conf in zip(texts, confidences):
            results.append(self.extract(text, conf))
        return results
