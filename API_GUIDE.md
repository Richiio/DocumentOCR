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

## Performance Tips

1. **Batch Processing**: For multiple documents, use `/extract-batch` instead of multiple `/extract` calls
2. **Disable Preprocessing**: If images are already high-quality, set `preprocess=false`
3. **GPU Acceleration**: Enable GPU for processing 100+ documents
4. **Caching**: Implement client-side caching for identical documents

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
