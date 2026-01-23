"""FastAPI REST API for document OCR pipeline."""
import logging
from typing import Optional, List
from pathlib import Path
import tempfile
from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.pipeline import DocumentOCRPipeline

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Document OCR API",
    description="Production-ready document OCR and metadata extraction service",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
)

# Mount static files
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Initialize pipeline
pipeline = DocumentOCRPipeline(use_paddle=True)


# Pydantic models for request/response validation
class ExtractionRequest(BaseModel):
    """Request model for metadata extraction."""
    preprocess: bool = True
    extract_metadata: bool = True


class ExtractionResponse(BaseModel):
    """Response model for extraction results."""
    status: str
    ocr_results: dict
    metadata: dict
    confidence_assessment: dict


@app.get("/")
async def read_root():
    """Serve the frontend home page."""
    index_path = Path(__file__).parent / "static" / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path), media_type="text/html")
    return {"message": "Document OCR API - visit /docs for API documentation"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Document OCR API",
        "version": "1.0.0",
        "ocr_engine": pipeline.ocr_engine_used
    }


@app.post("/extract", response_model=ExtractionResponse)
async def extract_document(
    file: UploadFile = File(...),
    preprocess: bool = True,
    extract_metadata: bool = True
):
    """
    Extract text and metadata from a document image.
    
    Args:
        file: Image file (PNG, JPG, etc.)
        preprocess: Apply image preprocessing
        extract_metadata: Extract metadata fields
        
    Returns:
        Dictionary with OCR results and extracted metadata
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Validate file extension
    allowed_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.pdf'}
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, 
                          detail=f"File type {file_ext} not supported. "
                                f"Supported: {allowed_extensions}")
    
    try:
        # Save uploaded file to temporary location
        with tempfile.NamedTemporaryFile(suffix=file_ext, delete=False) as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name
        
        # Process document
        logger.info(f"Processing uploaded file: {file.filename}")
        result = pipeline.process_document(
            tmp_path,
            preprocess=preprocess,
            extract_metadata=extract_metadata,
            save_output=False
        )
        
        # Clean up temporary file
        Path(tmp_path).unlink(missing_ok=True)
        
        if result["status"] != "success":
            raise HTTPException(status_code=422, detail=result.get("errors", ["Processing failed"]))
        
        return ExtractionResponse(
            status=result["status"],
            ocr_results=result["ocr_results"],
            metadata=result["metadata"],
            confidence_assessment=result["confidence_assessment"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing document: {e}")
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.post("/extract-batch")
async def extract_batch(
    files: List[UploadFile] = File(...),
    preprocess: bool = True,
    extract_metadata: bool = True
):
    """
    Extract text and metadata from multiple document images.
    
    Args:
        files: List of image files
        preprocess: Apply image preprocessing
        extract_metadata: Extract metadata fields
        
    Returns:
        Dictionary with batch processing results
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    try:
        temp_files = []
        
        # Save all uploaded files
        for file in files:
            if not file.filename:
                continue
            
            file_ext = Path(file.filename).suffix.lower()
            allowed_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.pdf'}
            
            if file_ext not in allowed_extensions:
                raise HTTPException(status_code=400,
                                  detail=f"File type {file_ext} not supported")
            
            with tempfile.NamedTemporaryFile(suffix=file_ext, delete=False) as tmp:
                content = await file.read()
                tmp.write(content)
                temp_files.append(tmp.name)
        
        # Process batch
        logger.info(f"Processing batch of {len(temp_files)} files")
        batch_result = pipeline.process_batch(
            temp_files,
            save_outputs=False
        )
        
        # Clean up temporary files
        for tmp_path in temp_files:
            Path(tmp_path).unlink(missing_ok=True)
        
        return JSONResponse(content=batch_result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing batch: {e}")
        raise HTTPException(status_code=500, detail=f"Batch processing error: {str(e)}")


@app.get("/config")
async def get_config():
    """Get current pipeline configuration."""
    return {
        "ocr_engine": pipeline.ocr_engine_used,
        "preprocessing_enabled": True,
        "metadata_extraction_enabled": True,
        "supported_fields": list(pipeline.extractor.patterns.keys())
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
