// Conversation Storage Service
const fs = require('fs').promises;
const path = require('path');
const { v4: uuidv4 } = require('uuid');

class ConversationStore {
    constructor() {
        this.dataDir = path.join(__dirname, '../../data');
        this.conversationsFile = path.join(this.dataDir, 'conversations.json');
        this.conversations = new Map();
        this.initialized = false;
    }

    /**
     * Initialize storage
     */
    async initialize() {
        if (this.initialized) return;

        try {
            // Create data directory if it doesn't exist
            await fs.mkdir(this.dataDir, { recursive: true });

            // Load existing conversations
            try {
                const data = await fs.readFile(this.conversationsFile, 'utf-8');
                const conversations = JSON.parse(data);
                this.conversations = new Map(Object.entries(conversations));
            } catch (error) {
                // File doesn't exist yet, start with empty map
                this.conversations = new Map();
            }

            this.initialized = true;
        } catch (error) {
            console.error('Failed to initialize conversation store:', error);
            throw error;
        }
    }

    /**
     * Save conversations to disk
     */
    async save() {
        try {
            const data = Object.fromEntries(this.conversations);
            await fs.writeFile(
                this.conversationsFile,
                JSON.stringify(data, null, 2),
                'utf-8'
            );
        } catch (error) {
            console.error('Failed to save conversations:', error);
            throw error;
        }
    }

    /**
     * Create new conversation
     */
    async createConversation(title = 'New Conversation') {
        await this.initialize();

        const id = uuidv4();
        const conversation = {
            id,
            title,
            messages: [],
            createdAt: new Date().toISOString(),
            updatedAt: new Date().toISOString()
        };

        this.conversations.set(id, conversation);
        await this.save();

        return conversation;
    }

    /**
     * Get conversation by ID
     */
    async getConversation(id) {
        await this.initialize();
        return this.conversations.get(id) || null;
    }

    /**
     * Get all conversations
     */
    async getAllConversations() {
        await this.initialize();
        return Array.from(this.conversations.values())
            .sort((a, b) => new Date(b.updatedAt) - new Date(a.updatedAt));
    }

    /**
     * Add message to conversation
     */
    async addMessage(conversationId, role, content, metadata = {}) {
        await this.initialize();

        const conversation = this.conversations.get(conversationId);
        if (!conversation) {
            throw new Error('Conversation not found');
        }

        const message = {
            id: uuidv4(),
            role,
            content,
            metadata,
            timestamp: new Date().toISOString()
        };

        conversation.messages.push(message);
        conversation.updatedAt = new Date().toISOString();

        await this.save();

        return message;
    }

    /**
     * Get conversation messages
     */
    async getMessages(conversationId, limit = null) {
        await this.initialize();

        const conversation = this.conversations.get(conversationId);
        if (!conversation) {
            return [];
        }

        const messages = conversation.messages;
        return limit ? messages.slice(-limit) : messages;
    }

    /**
     * Update conversation title
     */
    async updateTitle(conversationId, title) {
        await this.initialize();

        const conversation = this.conversations.get(conversationId);
        if (!conversation) {
            throw new Error('Conversation not found');
        }

        conversation.title = title;
        conversation.updatedAt = new Date().toISOString();

        await this.save();

        return conversation;
    }

    /**
     * Delete conversation
     */
    async deleteConversation(conversationId) {
        await this.initialize();

        const deleted = this.conversations.delete(conversationId);
        if (deleted) {
            await this.save();
        }

        return deleted;
    }

    /**
     * Clear all conversations
     */
    async clearAll() {
        await this.initialize();
        this.conversations.clear();
        await this.save();
    }
}

module.exports = new ConversationStore();
