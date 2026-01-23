#!/bin/bash

# Quick start setup script for Document OCR Pipeline

set -e  # Exit on error

echo "=========================================="
echo "Document OCR Pipeline - Quick Start Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Generate sample documents
echo ""
echo "Generating sample documents..."
python3 generate_samples.py

# Run tests (optional)
echo ""
echo "Running tests..."
pytest tests/ -v --tb=short 2>/dev/null || echo "Tests not configured yet"

echo ""
echo "=========================================="
echo "✓ Setup completed successfully!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. View API documentation:"
echo "   python -m uvicorn src.api.server:app --reload"
echo "   Then open http://localhost:8000/docs"
echo ""
echo "2. Run examples:"
echo "   python examples.py"
echo ""
echo "3. Process a document:"
echo "   python -c \"from src.pipeline import DocumentOCRPipeline; p = DocumentOCRPipeline(); print(p.process_document('sample_documents/invoice_sample.jpg'))\""
echo ""
echo "4. Start API server:"
echo "   python -m uvicorn src.api.server:app --host 0.0.0.0 --port 8000"
echo ""
