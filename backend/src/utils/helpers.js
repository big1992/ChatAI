// Utility helper functions

/**
 * Chunk text into smaller pieces for vector search
 */
function chunkText(text, maxChunkSize = 500, overlap = 50) {
    const chunks = [];
    const words = text.split(/\s+/);

    let currentChunk = [];
    let currentSize = 0;

    for (let i = 0; i < words.length; i++) {
        const word = words[i];
        currentChunk.push(word);
        currentSize += word.length + 1; // +1 for space

        if (currentSize >= maxChunkSize) {
            chunks.push(currentChunk.join(' '));

            // Keep overlap words for context
            const overlapWords = Math.min(overlap, currentChunk.length);
            currentChunk = currentChunk.slice(-overlapWords);
            currentSize = currentChunk.join(' ').length;
        }
    }

    if (currentChunk.length > 0) {
        chunks.push(currentChunk.join(' '));
    }

    return chunks;
}

/**
 * Approximate token count (rough estimate: 1 token ≈ 4 characters)
 */
function estimateTokens(text) {
    return Math.ceil(text.length / 4);
}

/**
 * Format date to readable string
 */
function formatDate(date) {
    return new Date(date).toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Create standardized error response
 */
function errorResponse(message, statusCode = 500, details = null) {
    return {
        error: true,
        message,
        statusCode,
        details,
        timestamp: new Date().toISOString()
    };
}

/**
 * Create standardized success response
 */
function successResponse(data, message = 'Success') {
    return {
        success: true,
        message,
        data,
        timestamp: new Date().toISOString()
    };
}

/**
 * Validate required fields in object
 */
function validateFields(obj, requiredFields) {
    const missing = requiredFields.filter(field => !obj[field]);

    if (missing.length > 0) {
        return {
            valid: false,
            missing
        };
    }

    return { valid: true };
}

/**
 * Sanitize filename for safe storage
 */
function sanitizeFilename(filename) {
    return filename
        .replace(/[^a-zA-Z0-9._-]/g, '_')
        .replace(/_{2,}/g, '_')
        .toLowerCase();
}

/**
 * Calculate cosine similarity between two vectors
 */
function cosineSimilarity(vecA, vecB) {
    if (vecA.length !== vecB.length) {
        throw new Error('Vectors must have the same length');
    }

    let dotProduct = 0;
    let normA = 0;
    let normB = 0;

    for (let i = 0; i < vecA.length; i++) {
        dotProduct += vecA[i] * vecB[i];
        normA += vecA[i] * vecA[i];
        normB += vecB[i] * vecB[i];
    }

    return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
}

module.exports = {
    chunkText,
    estimateTokens,
    formatDate,
    errorResponse,
    successResponse,
    validateFields,
    sanitizeFilename,
    cosineSimilarity
};
