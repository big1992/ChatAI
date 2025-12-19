// OpenAI Chat Service
const OpenAI = require('openai');
const { SYSTEM_PROMPT, MODEL_CONFIG } = require('../config/constants');

class ChatService {
    constructor() {
        this.openai = new OpenAI({
            apiKey: process.env.OPENAI_API_KEY
        });
    }

    /**
     * Generate chat completion
     */
    async generateResponse(messages, options = {}) {
        try {
            const response = await this.openai.chat.completions.create({
                ...MODEL_CONFIG,
                ...options,
                messages: [
                    { role: 'system', content: SYSTEM_PROMPT },
                    ...messages
                ]
            });

            return {
                content: response.choices[0].message.content,
                role: response.choices[0].message.role,
                functionCall: response.choices[0].message.function_call,
                finishReason: response.choices[0].finish_reason,
                usage: response.usage
            };
        } catch (error) {
            console.error('OpenAI API Error:', error);
            throw new Error(`Failed to generate response: ${error.message}`);
        }
    }

    /**
     * Generate streaming chat completion
     */
    async *generateStreamingResponse(messages, options = {}) {
        try {
            const stream = await this.openai.chat.completions.create({
                ...MODEL_CONFIG,
                ...options,
                messages: [
                    { role: 'system', content: SYSTEM_PROMPT },
                    ...messages
                ],
                stream: true
            });

            for await (const chunk of stream) {
                const delta = chunk.choices[0]?.delta;
                if (delta?.content) {
                    yield delta.content;
                }
            }
        } catch (error) {
            console.error('OpenAI Streaming Error:', error);
            throw new Error(`Failed to generate streaming response: ${error.message}`);
        }
    }

    /**
     * Generate chat completion with function calling
     */
    async generateWithFunctions(messages, functions, options = {}) {
        try {
            const response = await this.openai.chat.completions.create({
                ...MODEL_CONFIG,
                ...options,
                messages: [
                    { role: 'system', content: SYSTEM_PROMPT },
                    ...messages
                ],
                tools: functions.map(fn => ({
                    type: 'function',
                    function: fn
                })),
                tool_choice: 'auto'
            });

            const message = response.choices[0].message;

            return {
                content: message.content,
                role: message.role,
                toolCalls: message.tool_calls,
                finishReason: response.choices[0].finish_reason,
                usage: response.usage
            };
        } catch (error) {
            console.error('OpenAI Function Calling Error:', error);
            throw new Error(`Failed to generate response with functions: ${error.message}`);
        }
    }

    /**
     * Generate embeddings for text
     */
    async generateEmbedding(text) {
        try {
            const response = await this.openai.embeddings.create({
                model: process.env.EMBEDDING_MODEL || 'text-embedding-3-small',
                input: text
            });

            return response.data[0].embedding;
        } catch (error) {
            console.error('OpenAI Embedding Error:', error);
            throw new Error(`Failed to generate embedding: ${error.message}`);
        }
    }
}

module.exports = new ChatService();
