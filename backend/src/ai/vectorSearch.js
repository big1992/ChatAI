// Vector Search Service
const chatService = require('./chatService');
const { chunkText, cosineSimilarity } = require('../utils/helpers');
const { CHUNK_CONFIG } = require('../config/constants');
const { v4: uuidv4 } = require('uuid');

class VectorSearch {
    constructor() {
        // In-memory vector store
        this.documents = [];
        this.vectors = [];
    }

    /**
     * Add document to vector store
     */
    async addDocument(text, metadata = {}) {
        try {
            // Chunk the document
            const chunks = chunkText(text, CHUNK_CONFIG.maxSize, CHUNK_CONFIG.overlap);

            const documentId = uuidv4();
            const addedChunks = [];

            // Generate embeddings for each chunk
            for (let i = 0; i < chunks.length; i++) {
                const chunk = chunks[i];
                const embedding = await chatService.generateEmbedding(chunk);

                const chunkData = {
                    id: uuidv4(),
                    documentId,
                    text: chunk,
                    chunkIndex: i,
                    metadata: {
                        ...metadata,
                        totalChunks: chunks.length,
                        addedAt: new Date().toISOString()
                    }
                };

                this.documents.push(chunkData);
                this.vectors.push(embedding);
                addedChunks.push(chunkData);
            }

            return {
                documentId,
                chunksAdded: addedChunks.length,
                chunks: addedChunks
            };
        } catch (error) {
            console.error('Error adding document:', error);
            throw new Error(`Failed to add document: ${error.message}`);
        }
    }

    /**
     * Search for similar documents
     */
    async search(query, topK = 5, threshold = 0.5) {
        try {
            if (this.documents.length === 0) {
                return [];
            }

            // Generate embedding for query
            const queryEmbedding = await chatService.generateEmbedding(query);

            // Calculate similarities
            const results = this.documents.map((doc, index) => ({
                ...doc,
                similarity: cosineSimilarity(queryEmbedding, this.vectors[index])
            }));

            // Filter by threshold and sort by similarity
            const filteredResults = results
                .filter(result => result.similarity >= threshold)
                .sort((a, b) => b.similarity - a.similarity)
                .slice(0, topK);

            return filteredResults;
        } catch (error) {
            console.error('Error searching documents:', error);
            throw new Error(`Failed to search documents: ${error.message}`);
        }
    }

    /**
     * Get all documents
     */
    getAllDocuments() {
        return this.documents.map(doc => ({
            id: doc.id,
            documentId: doc.documentId,
            text: doc.text.substring(0, 100) + '...',
            metadata: doc.metadata
        }));
    }

    /**
     * Remove document by ID
     */
    removeDocument(documentId) {
        const initialLength = this.documents.length;

        // Find indices to remove
        const indicesToRemove = [];
        this.documents.forEach((doc, index) => {
            if (doc.documentId === documentId) {
                indicesToRemove.push(index);
            }
        });

        // Remove in reverse order to maintain indices
        indicesToRemove.reverse().forEach(index => {
            this.documents.splice(index, 1);
            this.vectors.splice(index, 1);
        });

        return {
            removed: initialLength - this.documents.length,
            success: indicesToRemove.length > 0
        };
    }

    /**
     * Clear all documents
     */
    clear() {
        this.documents = [];
        this.vectors = [];
    }

    /**
     * Get statistics
     */
    getStats() {
        return {
            totalDocuments: new Set(this.documents.map(d => d.documentId)).size,
            totalChunks: this.documents.length,
            vectorDimensions: this.vectors.length > 0 ? this.vectors[0].length : 0
        };
    }
}

module.exports = new VectorSearch();
