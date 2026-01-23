# API Integration Guide

Complete guide for integrating the Document OCR API into your systems.

## REST API Overview

The OCR pipeline is exposed via FastAPI with automatic API documentation.

### Base URL
```
http://localhost:8000
```

### Authentication
Currently supports no authentication (suitable for internal networks). For production, implement:
- API Key authentication
- JWT tokens
- OAuth2

### Response Format
All responses are JSON with consistent structure:

```json
{
  "status": "success|error",
  "data": {...},
  "errors": [],
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## API Endpoints

### 1. Health Check

**Endpoint:** `GET /health`

Check if the service is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "Document OCR API",
  "version": "1.0.0",
  "ocr_engine": "paddle"
}
```

**Example:**
```bash
curl http://localhost:8000/health
```

---

### 2. Extract from Single Document

**Endpoint:** `POST /extract`

Process a single document image and extract text and metadata.

**Parameters:**
- `file` (form-data, required): Image file
  - Supported formats: PNG, JPG, JPEG, BMP, TIFF, PDF
  - Max size: 50 MB
- `preprocess` (query, optional): Apply image preprocessing (default: true)
- `extract_metadata` (query, optional): Extract metadata fields (default: true)

**Response:**
```json
{
  "status": "success",
  "ocr_results": {
    "full_text": "Invoice #INV-001...",
    "confidence": 0.9234,
    "num_text_regions": 45,
    "detailed_regions": [
      {
        "text": "Invoice",
        "confidence": 0.9876,
        "bbox": [[10, 20], [50, 20], [50, 35], [10, 35]]
      }
    ]
  },
  "metadata": {
    "extracted_fields": {
      "invoice_number": "INV-001",
      "date": "2024-01-15",
      "amount": "1500.00",
      "email": "contact@company.com"
    },
    "field_confidences": {
      "invoice_number": 0.98,
      "date": 0.95,
      "amount": 0.92,
      "email": 0.99
    }
  },
  "confidence_assessment": {
    "ocr_quality": "high",
    "metadata_quality": "high",
    "overall_confidence": 0.8934,
    "recommendation": "auto_accept"
  }
}
```

**Examples:**

```bash
# Basic extraction
curl -X POST "http://localhost:8000/extract" \
  -F "file=@invoice.jpg"

# With parameters
curl -X POST "http://localhost:8000/extract" \
  -F "file=@invoice.jpg" \
  -F "preprocess=true" \
  -F "extract_metadata=true"
```

**Python Client:**
```python
import requests

with open('invoice.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post(
        'http://localhost:8000/extract',
        files=files,
        params={'preprocess': True, 'extract_metadata': True}
    )

result = response.json()
print(f"Status: {result['status']}")
print(f"Confidence: {result['confidence_assessment']['overall_confidence']}")
```

**JavaScript Client:**
```javascript
const formData = new FormData();
formData.append('file', document.getElementById('fileInput').files[0]);

const response = await fetch('http://localhost:8000/extract', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log('Recommendation:', result.confidence_assessment.recommendation);
```

---

### 3. Batch Extract

**Endpoint:** `POST /extract-batch`

Process multiple documents in a single request.

**Parameters:**
- `files` (form-data, required): Multiple image files
- `preprocess` (query, optional): Apply preprocessing (default: true)
- `extract_metadata` (query, optional): Extract metadata (default: true)

**Response:**
```json
{
  "total_documents": 3,
  "successful": 3,
  "failed": 0,
  "statistics": {
    "average_ocr_confidence": 0.8712,
    "average_fields_extracted": 4.2,
    "confidence_distribution": {
      "high": 2,
      "medium": 1,
      "low": 0
    }
  },
  "results": [
    {
      "status": "success",
      "source_file": "invoice1.jpg",
      "ocr_results": {...},
      "metadata": {...},
      "confidence_assessment": {...}
    },
    ...
  ]
}
```

**Examples:**

```bash
curl -X POST "http://localhost:8000/extract-batch" \
  -F "files=@invoice1.jpg" \
  -F "files=@invoice2.jpg" \
  -F "files=@invoice3.jpg"
```

**Python Client:**
```python
import requests

files = [
    ('files', open('invoice1.jpg', 'rb')),
    ('files', open('invoice2.jpg', 'rb')),
    ('files', open('invoice3.jpg', 'rb'))
]

response = requests.post(
    'http://localhost:8000/extract-batch',
    files=files
)

batch_result = response.json()
print(f"Processed: {batch_result['successful']}/{batch_result['total_documents']}")
print(f"Avg Confidence: {batch_result['statistics']['average_ocr_confidence']}")
```

---

### 4. Get Configuration

**Endpoint:** `GET /config`

Get current pipeline configuration and supported fields.

**Response:**
```json
{
  "ocr_engine": "paddle",
  "preprocessing_enabled": true,
  "metadata_extraction_enabled": true,
  "supported_fields": [
    "invoice_number",
    "date",
    "email",
    "phone",
    "amount",
    "company_name",
    "customer_name",
    "address",
    "zip_code",
    "tax_id"
  ]
}
```

---

## Error Handling

### Status Codes

| Code | Meaning | Solution |
|------|---------|----------|
| 200 | Success | Process response |
| 400 | Bad Request | Check request format/parameters |
| 413 | Payload Too Large | File exceeds 50MB limit |
| 415 | Unsupported Format | Use PNG, JPG, BMP, TIFF, or PDF |
| 422 | Processing Failed | Check image quality/content |
| 500 | Server Error | Check server logs |

### Error Response Format

```json
{
  "detail": "File type .gif not supported. Supported: {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.pdf'}"
}
```

### Common Issues & Solutions

**Issue: "File type not supported"**
```
Solution: Convert to PNG or JPG
```

**Issue: "Processing failed"**
```
Possible causes:
- Image too small or low quality
- Corrupted file
- Unsupported document type

Solution: Check image, try different file
```

**Issue: Timeout error**
```
Solution: Split batch into smaller groups
```

---

## Integration Examples

### Example 1: Simple Web Form

```html
<!DOCTYPE html>
<html>
<head>
    <title>Document OCR</title>
</head>
<body>
    <h1>Extract Document Data</h1>
    <form id="ocrForm">
        <input type="file" id="fileInput" accept="image/*" required>
        <button type="submit">Extract</button>
    </form>
    <div id="results"></div>

    <script>
        document.getElementById('ocrForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const file = document.getElementById('fileInput').files[0];
            const formData = new FormData();
            formData.append('file', file);
            
            const response = await fetch('http://localhost:8000/extract', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            const html = `
                <h2>Results</h2>
                <p><strong>Status:</strong> ${result.status}</p>
                <p><strong>Confidence:</strong> ${(result.confidence_assessment.overall_confidence * 100).toFixed(1)}%</strong></p>
                <h3>Extracted Fields:</h3>
                <ul>
                    ${Object.entries(result.metadata.extracted_fields || {})
                        .map(([k, v]) => `<li>${k}: ${v}</li>`)
                        .join('')}
                </ul>
                <p><strong>Recommendation:</strong> ${result.confidence_assessment.recommendation}</p>
            `;
            
            document.getElementById('results').innerHTML = html;
        });
    </script>
</body>
</html>
```

### Example 2: Document Processing Pipeline

```python
import requests
import json
from pathlib import Path

class OCRClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def health_check(self):
        """Check service health."""
        response = requests.get(f"{self.base_url}/health")
        return response.json()
    
    def extract(self, image_path, preprocess=True, extract_metadata=True):
        """Extract from single document."""
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{self.base_url}/extract",
                files=files,
                params={
                    'preprocess': preprocess,
                    'extract_metadata': extract_metadata
                }
            )
        
        if response.status_code != 200:
            raise Exception(f"API Error: {response.text}")
        
        return response.json()
    
    def batch_extract(self, image_paths):
        """Extract from multiple documents."""
        files = [('files', open(path, 'rb')) for path in image_paths]
        response = requests.post(
            f"{self.base_url}/extract-batch",
            files=files
        )
        
        for f in files:
            f[1].close()
        
        if response.status_code != 200:
            raise Exception(f"API Error: {response.text}")
        
        return response.json()
    
    def get_config(self):
        """Get API configuration."""
        response = requests.get(f"{self.base_url}/config")
        return response.json()


# Usage
client = OCRClient()

# Check health
print(client.health_check())

# Process single document
result = client.extract("invoice.jpg")

# Check recommendation
if result['confidence_assessment']['recommendation'] == 'auto_accept':
    # Store extracted data in database
    for field, value in result['metadata']['extracted_fields'].items():
        print(f"{field}: {value}")
else:
    # Flag for manual review
    print("Manual review required")

# Process batch
batch_results = client.batch_extract(['doc1.jpg', 'doc2.jpg', 'doc3.jpg'])
print(f"Processed: {batch_results['successful']}/{batch_results['total_documents']}")
```

### Example 3: Database Integration

```python
import requests
import sqlite3
from datetime import datetime

def save_extraction_result(db_path, result):
    """Save OCR result to SQLite database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create table if not exists
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY,
            filename TEXT,
            extracted_text TEXT,
            confidence REAL,
            fields JSON,
            recommendation TEXT,
            created_at TIMESTAMP,
            status TEXT
        )
    ''')
    
    # Insert result
    cursor.execute('''
        INSERT INTO documents 
        (filename, extracted_text, confidence, fields, recommendation, created_at, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        result['source_file'],
        result['ocr_results']['full_text'],
        result['confidence_assessment']['overall_confidence'],
        json.dumps(result['metadata']['extracted_fields']),
        result['confidence_assessment']['recommendation'],
        datetime.now(),
        result['status']
    ))
    
    conn.commit()
    conn.close()


# Usage
client = OCRClient()
result = client.extract("invoice.jpg")
save_extraction_result("ocr_results.db", result)
```

### Example 4: Microservices Architecture

```yaml
# docker-compose.yml for deploying OCR service

version: '3.8'

services:
  ocr-api:
    image: ocr-pipeline:latest
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
      - OCR_ENGINE=paddle
      - USE_GPU=false
    volumes:
      - ./results:/app/results
    restart: unless-stopped

  # Optional: Postgres for storing results
  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=ocr_results
      - POSTGRES_PASSWORD=secure_password
    ports:
      - "5432:5432"

  # Optional: Redis for caching
  cache:
    image: redis:7
    ports:
      - "6379:6379"
```

---

## Performance Tips

1. **Batch Processing**: For multiple documents, use `/extract-batch` instead of multiple `/extract` calls
2. **Disable Preprocessing**: If images are already high-quality, set `preprocess=false`
3. **GPU Acceleration**: Enable GPU for processing 100+ documents
4. **Caching**: Implement client-side caching for identical documents

---

## Production Deployment

### Security Checklist
- [ ] Enable API authentication (API key or JWT)
- [ ] Implement rate limiting
- [ ] Use HTTPS/TLS
- [ ] Validate file uploads
- [ ] Implement CORS properly
- [ ] Add request logging
- [ ] Monitor resource usage

### Scaling
- Use multiple API workers (uvicorn with --workers)
- Load balance with nginx/HAProxy
- Use message queue for async processing (Celery)
- Cache OCR results in Redis

### Monitoring
```bash
# Check service health regularly
curl -s http://localhost:8000/health

# Monitor logs
tail -f ocr_pipeline.log

# Track performance metrics
curl http://localhost:8000/metrics  # If Prometheus enabled
```

---

**Last Updated:** January 2026
