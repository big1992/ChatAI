// File Upload API Routes
const express = require('express');
const router = express.Router();
const multer = require('multer');
const fileProcessor = require('../storage/fileProcessor');
const vectorSearch = require('../ai/vectorSearch');
const { errorResponse, successResponse } = require('../utils/helpers');
const { FILE_CONFIG } = require('../config/constants');

// Configure multer for file uploads
const upload = multer({
    storage: multer.memoryStorage(),
    limits: {
        fileSize: FILE_CONFIG.maxSize
    },
    fileFilter: (req, file, cb) => {
        // Preserve UTF-8 encoding for Thai filenames
        file.originalname = Buffer.from(file.originalname, 'latin1').toString('utf8');

        const ext = '.' + file.originalname.split('.').pop().toLowerCase();
        if (FILE_CONFIG.supportedTypes.includes(ext)) {
            cb(null, true);
        } else {
            cb(new Error(`Unsupported file type. Supported types: ${FILE_CONFIG.supportedTypes.join(', ')}`));
        }
    }
});

/**
 * POST /api/files/upload
 * Upload file for vector search
 */
router.post('/upload', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json(errorResponse('No file uploaded', 400));
        }

        const { extractedText } = req.body;
        const fileData = await fileProcessor.processFile(req.file, extractedText);

        res.json(successResponse(fileData, 'File uploaded and processed successfully'));
    } catch (error) {
        console.error('Upload error:', error);
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * POST /api/files/search
 * Search uploaded documents
 */
router.post('/search', async (req, res) => {
    try {
        const { query, topK = 5, threshold = 0.5 } = req.body;

        if (!query) {
            return res.status(400).json(errorResponse('Query is required', 400));
        }

        const results = await vectorSearch.search(query, topK, threshold);

        res.json(successResponse({
            query,
            resultsFound: results.length,
            results: results.map(r => ({
                text: r.text,
                similarity: r.similarity,
                metadata: r.metadata
            }))
        }));
    } catch (error) {
        console.error('Search error:', error);
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * GET /api/files
 * List all uploaded files
 */
router.get('/', async (req, res) => {
    try {
        const files = fileProcessor.getAllFiles();
        const stats = vectorSearch.getStats();

        res.json(successResponse({
            files,
            stats
        }));
    } catch (error) {
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * DELETE /api/files/:id
 * Delete uploaded file
 */
router.delete('/:id', async (req, res) => {
    try {
        const deleted = await fileProcessor.deleteFile(req.params.id);

        if (!deleted) {
            return res.status(404).json(errorResponse('File not found', 404));
        }

        res.json(successResponse({ deleted: true }));
    } catch (error) {
        res.status(500).json(errorResponse(error.message));
    }
});

module.exports = router;
