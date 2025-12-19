// File Processing Service
const fs = require('fs').promises;
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const { PDFParse } = require('pdf-parse');
const vectorSearch = require('../ai/vectorSearch');

class FileProcessor {
    constructor() {
        this.uploadDir = path.join(__dirname, '../../uploads');
        this.files = new Map();
    }

    /**
     * Initialize upload directory
     */
    async initialize() {
        try {
            await fs.mkdir(this.uploadDir, { recursive: true });
        } catch (error) {
            console.error('Failed to create upload directory:', error);
        }
    }

    /**
     * Process uploaded file
     */
    async processFile(file, extractedText = null) {
        await this.initialize();

        try {
            const fileId = uuidv4();
            const filename = file.originalname;
            const filepath = path.join(this.uploadDir, `${fileId}_${filename}`);

            // Save file to disk
            await fs.writeFile(filepath, file.buffer);

            // Extract text content (use provided text or extract from file)
            let content = extractedText;
            if (!content) {
                content = await this.extractText(filepath, file.mimetype);
            }

            // Add to vector search
            const vectorResult = await vectorSearch.addDocument(content, {
                filename,
                fileId,
                mimetype: file.mimetype,
                size: file.size
            });

            // Store file metadata
            const fileData = {
                id: fileId,
                filename,
                filepath,
                mimetype: file.mimetype,
                size: file.size,
                documentId: vectorResult.documentId,
                chunksCount: vectorResult.chunksAdded,
                uploadedAt: new Date().toISOString()
            };

            this.files.set(fileId, fileData);

            return fileData;
        } catch (error) {
            console.error('Error processing file:', error);
            throw new Error(`Failed to process file: ${error.message}`);
        }
    }

    /**
     * Extract text from file based on type
     */
    async extractText(filepath, mimetype) {
        try {
            // Handle PDF files
            if (mimetype === 'application/pdf') {
                try {
                    const dataBuffer = await fs.readFile(filepath);
                    const uint8Data = new Uint8Array(dataBuffer);
                    const parser = new PDFParse(uint8Data);

                    // Try standard text extraction first
                    let text = await parser.getText();

                    // If text is minimal (likely scanned), try standard OCR via Tesseract
                    // Note: Since we can't reliably render to image without external tools in this env,
                    // we will return what we have. If the user installed pdf-parse@2.4.5,
                    // it might have image extraction capabilities, but standard usage is text.

                    // Using basic text for now to ensure stability
                    return text || "";
                } catch (pdfError) {
                    console.error('PDF parsing error:', pdfError);
                    throw new Error(`PDF parsing failed: ${pdfError.message}`);
                }
            }

            // Handle text-based files
            const content = await fs.readFile(filepath, 'utf-8');

            // Handle different file types
            if (mimetype === 'application/json') {
                // Pretty print JSON
                const json = JSON.parse(content);
                return JSON.stringify(json, null, 2);
            } else if (mimetype === 'text/csv') {
                // CSV is already text, return as-is
                return content;
            } else {
                // Plain text, markdown, logs, etc.
                return content;
            }
        } catch (error) {
            throw new Error(`Failed to extract text: ${error.message}`);
        }
    }

    /**
     * Get all uploaded files
     */
    getAllFiles() {
        return Array.from(this.files.values());
    }

    /**
     * Get file by ID
     */
    getFile(fileId) {
        return this.files.get(fileId) || null;
    }

    /**
     * Delete file
     */
    async deleteFile(fileId) {
        const file = this.files.get(fileId);
        if (!file) {
            return false;
        }

        try {
            // Remove from vector search
            vectorSearch.removeDocument(file.documentId);

            // Delete file from disk
            await fs.unlink(file.filepath);

            // Remove from map
            this.files.delete(fileId);

            return true;
        } catch (error) {
            console.error('Error deleting file:', error);
            return false;
        }
    }

    /**
     * Clear all files
     */
    async clearAll() {
        for (const fileId of this.files.keys()) {
            await this.deleteFile(fileId);
        }
    }
}

module.exports = new FileProcessor();
