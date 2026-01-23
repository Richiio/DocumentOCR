/**
 * Document OCR Frontend - JavaScript Application
 * Handles file upload, API communication, and result display
 */

class DocumentOCRApp {
    constructor() {
        this.apiBaseUrl = '/api';
        this.initializeElements();
        this.attachEventListeners();
    }

    /**
     * Initialize DOM elements
     */
    initializeElements() {
        this.uploadArea = document.getElementById('upload-area');
        this.fileInput = document.getElementById('file-input');
        this.uploadButton = document.getElementById('upload-button');
        this.resultContainer = document.getElementById('result-container');
        this.extractedTextBox = document.getElementById('extracted-text');
        this.metadataContainer = document.getElementById('metadata-container');
        this.confidenceInfo = document.getElementById('confidence-info');
        this.processingSpinner = document.getElementById('processing-spinner');
        this.resetButton = document.getElementById('reset-button');
        this.downloadButton = document.getElementById('download-button');
        this.fileName = document.getElementById('file-name');
    }

    /**
     * Attach event listeners
     */
    attachEventListeners() {
        // File upload
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        this.uploadButton.addEventListener('click', () => this.fileInput.click());

        // Drag and drop
        this.uploadArea.addEventListener('dragover', (e) => this.handleDragOver(e));
        this.uploadArea.addEventListener('dragleave', (e) => this.handleDragLeave(e));
        this.uploadArea.addEventListener('drop', (e) => this.handleDrop(e));

        // Reset button
        this.resetButton.addEventListener('click', () => this.reset());

        // Download button
        this.downloadButton.addEventListener('click', () => this.downloadResults());

        // Keyboard shortcut (Ctrl+U for upload)
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'u') {
                e.preventDefault();
                this.fileInput.click();
            }
        });
    }

    /**
     * Handle file selection from input
     */
    handleFileSelect(event) {
        const files = event.target.files;
        if (files.length > 0) {
            this.processFile(files[0]);
        }
    }

    /**
     * Handle drag over event
     */
    handleDragOver(event) {
        event.preventDefault();
        this.uploadArea.classList.add('dragover');
    }

    /**
     * Handle drag leave event
     */
    handleDragLeave(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragover');
    }

    /**
     * Handle drop event
     */
    handleDrop(event) {
        event.preventDefault();
        this.uploadArea.classList.remove('dragover');

        const files = event.dataTransfer.files;
        if (files.length > 0) {
            this.processFile(files[0]);
        }
    }

    /**
     * Validate and process file
     */
    processFile(file) {
        // Validate file type
        const allowedTypes = [
            'image/png',
            'image/jpeg',
            'image/jpg',
            'image/bmp',
            'image/tiff',
            'application/pdf'
        ];

        if (!allowedTypes.includes(file.type)) {
            this.showError(`Invalid file type. Supported: PNG, JPG, BMP, TIFF, PDF`);
            return;
        }

        // Validate file size (50MB)
        const maxSize = 50 * 1024 * 1024;
        if (file.size > maxSize) {
            this.showError(`File size too large. Maximum: 50MB`);
            return;
        }

        this.uploadFile(file);
    }

    /**
     * Upload file and extract data
     */
    async uploadFile(file) {
        this.fileName.textContent = file.name;
        this.showProcessing();

        const formData = new FormData();
        formData.append('file', file);
        formData.append('preprocess', true);
        formData.append('extract_metadata', true);

        try {
            const response = await fetch('/extract', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Processing failed');
            }

            const result = await response.json();
            this.displayResults(result);
        } catch (error) {
            console.error('Error:', error);
            this.showError(`Processing error: ${error.message}`);
        } finally {
            this.hideProcessing();
        }
    }

    /**
     * Display extraction results
     */
    displayResults(result) {
        if (result.status !== 'success') {
            this.showError('Processing failed. Please try again.');
            return;
        }

        // Display extracted text
        const ocrText = result.ocr_results.full_text || 'No text extracted';
        this.extractedTextBox.textContent = ocrText;

        // Display metadata
        this.displayMetadata(result.metadata, result.ocr_results.confidence);

        // Display confidence assessment
        this.displayConfidence(result.confidence_assessment);

        // Show result container
        this.resultContainer.classList.remove('hidden');
        this.downloadButton.classList.remove('hidden');

        // Scroll to results
        setTimeout(() => {
            this.resultContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
    }

    /**
     * Display extracted metadata fields
     */
    displayMetadata(metadata, ocrConfidence) {
        const fields = metadata.extracted_fields || {};
        const fieldConfidences = metadata.field_confidences || {};

        if (Object.keys(fields).length === 0) {
            this.metadataContainer.innerHTML = '<p class="no-metadata">No metadata fields extracted</p>';
            return;
        }

        let html = '<div class="metadata-grid">';
        html += `<div class="metadata-field"><span class="label">OCR Confidence:</span><span class="value confidence-${this.getConfidenceLevel(ocrConfidence)}">${(ocrConfidence * 100).toFixed(1)}%</span></div>`;

        for (const [field, value] of Object.entries(fields)) {
            const confidence = fieldConfidences[field] || 0;
            const confidenceLevel = this.getConfidenceLevel(confidence);
            const displayField = field.replace(/_/g, ' ').toUpperCase();

            html += `
                <div class="metadata-field">
                    <span class="label">${displayField}</span>
                    <span class="value">${this.escapeHtml(String(value))}</span>
                    <span class="confidence confidence-${confidenceLevel}">${(confidence * 100).toFixed(0)}%</span>
                </div>
            `;
        }
        html += '</div>';

        this.metadataContainer.innerHTML = html;
    }

    /**
     * Display confidence assessment
     */
    displayConfidence(assessment) {
        const confidence = assessment.overall_confidence || 0;
        const recommendation = assessment.recommendation || 'unknown';
        const ocrQuality = assessment.ocr_quality || 'unknown';
        const metadataQuality = assessment.metadata_quality || 'unknown';

        const recommendationText = {
            'auto_accept': '✓ Recommended for automatic acceptance',
            'auto_accept_with_review': '⚠ Recommended for review before acceptance',
            'manual_review': '✗ Requires manual review'
        };

        const overallColor = confidence >= 0.85 ? 'high' : confidence >= 0.7 ? 'medium' : 'low';

        let html = `
            <div class="confidence-assessment">
                <h3>Quality Assessment</h3>
                <div class="assessment-grid">
                    <div class="assessment-item">
                        <span class="label">Overall Confidence</span>
                        <div class="confidence-bar">
                            <div class="confidence-fill confidence-${overallColor}" style="width: ${confidence * 100}%"></div>
                        </div>
                        <span class="value">${(confidence * 100).toFixed(1)}%</span>
                    </div>
                    <div class="assessment-item">
                        <span class="label">OCR Quality</span>
                        <span class="badge badge-${ocrQuality}">${ocrQuality.toUpperCase()}</span>
                    </div>
                    <div class="assessment-item">
                        <span class="label">Metadata Quality</span>
                        <span class="badge badge-${metadataQuality}">${metadataQuality.toUpperCase()}</span>
                    </div>
                    <div class="assessment-item full-width">
                        <span class="recommendation recommendation-${recommendation}">
                            ${recommendationText[recommendation] || 'Unknown'}
                        </span>
                    </div>
                </div>
            </div>
        `;

        this.confidenceInfo.innerHTML = html;
    }

    /**
     * Get confidence level (high/medium/low)
     */
    getConfidenceLevel(confidence) {
        if (confidence >= 0.85) return 'high';
        if (confidence >= 0.7) return 'medium';
        return 'low';
    }

    /**
     * Escape HTML special characters
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Show processing spinner
     */
    showProcessing() {
        this.processingSpinner.classList.remove('hidden');
        this.uploadArea.classList.add('processing');
    }

    /**
     * Hide processing spinner
     */
    hideProcessing() {
        this.processingSpinner.classList.add('hidden');
        this.uploadArea.classList.remove('processing');
    }

    /**
     * Show error message
     */
    showError(message) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.innerHTML = `
            <div class="error-content">
                <span class="error-icon">⚠️</span>
                <span class="error-text">${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" class="error-close">×</button>
            </div>
        `;

        document.body.insertBefore(errorDiv, document.body.firstChild);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (errorDiv.parentElement) {
                errorDiv.remove();
            }
        }, 5000);
    }

    /**
     * Reset application state
     */
    reset() {
        this.fileInput.value = '';
        this.resultContainer.classList.add('hidden');
        this.downloadButton.classList.add('hidden');
        this.fileName.textContent = 'No file selected';
        this.extractedTextBox.textContent = '';
        this.metadataContainer.innerHTML = '';
        this.confidenceInfo.innerHTML = '';
        this.uploadArea.classList.remove('dragover', 'processing');
    }

    /**
     * Download results as JSON
     */
    downloadResults() {
        const fileName = this.fileName.textContent || 'ocr_result.json';
        const results = {
            file: fileName,
            extracted_text: this.extractedTextBox.textContent,
            timestamp: new Date().toISOString()
        };

        const dataStr = JSON.stringify(results, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `${fileName.split('.')[0]}_results.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
    }
}

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DocumentOCRApp();
});
