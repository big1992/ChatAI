// Chat API Routes
const express = require('express');
const router = express.Router();
const chatService = require('../ai/chatService');
const functionCalling = require('../ai/functionCalling');
const vectorSearch = require('../ai/vectorSearch');
const conversationStore = require('../storage/conversationStore');
const { errorResponse, successResponse, validateFields } = require('../utils/helpers');

/**
 * POST /api/chat
 * Send a message and get AI response
 */
router.post('/chat', async (req, res) => {
    try {
        const { message, conversationId } = req.body;

        // Validate input
        const validation = validateFields(req.body, ['message']);
        if (!validation.valid) {
            return res.status(400).json(
                errorResponse(`Missing required fields: ${validation.missing.join(', ')}`, 400)
            );
        }

        // Get or create conversation
        let conversation;
        if (conversationId) {
            conversation = await conversationStore.getConversation(conversationId);
            if (!conversation) {
                return res.status(404).json(errorResponse('Conversation not found', 404));
            }
        } else {
            conversation = await conversationStore.createConversation();
        }

        // Add user message
        await conversationStore.addMessage(conversation.id, 'user', message);

        // Get conversation history
        const messages = await conversationStore.getMessages(conversation.id);
        const chatMessages = messages.map(m => {
            // Handle function messages properly
            if (m.role === 'function') {
                return {
                    role: 'function',
                    name: m.metadata?.functionName || 'unknown_function',
                    content: m.content
                };
            }
            // Regular messages
            return {
                role: m.role,
                content: m.content
            };
        });

        // **RAG: Automatic vector search for relevant context**
        let contextInfo = null;
        const stats = vectorSearch.getStats();

        if (stats.totalChunks > 0) {
            // Automatically retrieve relevant documents
            const searchResults = await vectorSearch.search(message, 5, 0.3); // Top 5, threshold 0.3

            if (searchResults.length > 0) {
                const context = searchResults
                    .map((r, idx) => `[Document ${idx + 1}: ${r.metadata.filename} (Relevance: ${(r.similarity * 100).toFixed(1)}%)]\n${r.text}`)
                    .join('\n\n---\n\n');

                // Inject context into the conversation
                chatMessages.push({
                    role: 'system',
                    content: `You have access to the following relevant documents. Use them to answer the user's question. Always cite which document you're referencing:\n\n${context}\n\nRemember to cite your sources when using information from these documents.`
                });

                contextInfo = searchResults.map(r => ({
                    text: r.text.substring(0, 200) + '...',
                    similarity: r.similarity,
                    source: r.metadata.filename
                }));
            }
        }

        // Get function definitions
        const functions = functionCalling.getFunctionDefinitions();

        // Generate response with function calling
        const response = await chatService.generateWithFunctions(chatMessages, functions);

        // Process function calls if any
        let functionResults = null;
        if (response.toolCalls && response.toolCalls.length > 0) {
            functionResults = await functionCalling.processToolCalls(response.toolCalls);

            // Add function results to conversation
            for (const result of functionResults) {
                await conversationStore.addMessage(
                    conversation.id,
                    'function',
                    JSON.stringify(result),
                    { functionName: result.functionName }
                );
            }

            // Generate final response with function results
            const functionMessages = [
                ...chatMessages,
                { role: 'assistant', content: response.content || '', tool_calls: response.toolCalls },
                ...functionResults.map(r => ({
                    role: 'tool',
                    tool_call_id: r.toolCallId,
                    content: JSON.stringify(r.result)
                }))
            ];

            const finalResponse = await chatService.generateResponse(functionMessages);

            // Add assistant response
            await conversationStore.addMessage(conversation.id, 'assistant', finalResponse.content);

            return res.json(successResponse({
                conversationId: conversation.id,
                message: finalResponse.content,
                functionCalls: functionResults,
                context: contextInfo,
                ragEnabled: contextInfo !== null,
                usage: finalResponse.usage
            }));
        }

        // No function calls, just add response
        await conversationStore.addMessage(conversation.id, 'assistant', response.content);

        res.json(successResponse({
            conversationId: conversation.id,
            message: response.content,
            context: contextInfo,
            ragEnabled: contextInfo !== null,
            usage: response.usage
        }));

    } catch (error) {
        console.error('Chat error:', error);
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * POST /api/chat/stream
 * Send a message and get streaming AI response
 */
router.post('/chat/stream', async (req, res) => {
    try {
        const { message, conversationId } = req.body;

        const validation = validateFields(req.body, ['message']);
        if (!validation.valid) {
            return res.status(400).json(
                errorResponse(`Missing required fields: ${validation.missing.join(', ')}`, 400)
            );
        }

        // Get or create conversation
        let conversation;
        if (conversationId) {
            conversation = await conversationStore.getConversation(conversationId);
            if (!conversation) {
                return res.status(404).json(errorResponse('Conversation not found', 404));
            }
        } else {
            conversation = await conversationStore.createConversation();
        }

        // Add user message
        await conversationStore.addMessage(conversation.id, 'user', message);

        // Get conversation history
        const messages = await conversationStore.getMessages(conversation.id);
        const chatMessages = messages.map(m => ({
            role: m.role,
            content: m.content
        }));

        // Set up SSE
        res.setHeader('Content-Type', 'text/event-stream');
        res.setHeader('Cache-Control', 'no-cache');
        res.setHeader('Connection', 'keep-alive');

        // Send conversation ID first
        res.write(`data: ${JSON.stringify({ type: 'conversationId', data: conversation.id })}\n\n`);

        let fullResponse = '';

        // Stream response
        for await (const chunk of chatService.generateStreamingResponse(chatMessages)) {
            fullResponse += chunk;
            res.write(`data: ${JSON.stringify({ type: 'chunk', data: chunk })}\n\n`);
        }

        // Add assistant response to conversation
        await conversationStore.addMessage(conversation.id, 'assistant', fullResponse);

        // Send done signal
        res.write(`data: ${JSON.stringify({ type: 'done' })}\n\n`);
        res.end();

    } catch (error) {
        console.error('Streaming error:', error);
        res.write(`data: ${JSON.stringify({ type: 'error', data: error.message })}\n\n`);
        res.end();
    }
});

/**
 * GET /api/conversations
 * Get all conversations
 */
router.get('/conversations', async (req, res) => {
    try {
        const conversations = await conversationStore.getAllConversations();
        res.json(successResponse(conversations));
    } catch (error) {
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * GET /api/conversations/:id
 * Get specific conversation
 */
router.get('/conversations/:id', async (req, res) => {
    try {
        const conversation = await conversationStore.getConversation(req.params.id);
        if (!conversation) {
            return res.status(404).json(errorResponse('Conversation not found', 404));
        }
        res.json(successResponse(conversation));
    } catch (error) {
        res.status(500).json(errorResponse(error.message));
    }
});

/**
 * DELETE /api/conversations/:id
 * Delete conversation
 */
router.delete('/conversations/:id', async (req, res) => {
    try {
        const deleted = await conversationStore.deleteConversation(req.params.id);
        if (!deleted) {
            return res.status(404).json(errorResponse('Conversation not found', 404));
        }
        res.json(successResponse({ deleted: true }));
    } catch (error) {
        res.status(500).json(errorResponse(error.message));
    }
});

module.exports = router;
