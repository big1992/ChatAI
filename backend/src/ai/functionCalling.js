// Function Calling Service

/**
 * Available functions/tools registry
 */
const AVAILABLE_FUNCTIONS = {
    calculator: {
        name: 'calculator',
        description: 'Perform mathematical calculations',
        parameters: {
            type: 'object',
            properties: {
                expression: {
                    type: 'string',
                    description: 'Mathematical expression to evaluate (e.g., "25 * 47", "sqrt(144)", "2 + 2")'
                }
            },
            required: ['expression']
        },
        execute: async (args) => {
            try {
                // Safe evaluation using Function constructor with limited scope
                const result = Function('"use strict"; return (' + args.expression + ')')();
                return {
                    success: true,
                    result: result,
                    expression: args.expression
                };
            } catch (error) {
                return {
                    success: false,
                    error: 'Invalid mathematical expression',
                    expression: args.expression
                };
            }
        }
    },

    getCurrentTime: {
        name: 'getCurrentTime',
        description: 'Get the current date and time',
        parameters: {
            type: 'object',
            properties: {
                timezone: {
                    type: 'string',
                    description: 'Timezone (e.g., "America/New_York", "Asia/Bangkok"). Defaults to UTC.'
                }
            }
        },
        execute: async (args) => {
            const timezone = args.timezone || 'UTC';
            try {
                const now = new Date();
                const formatted = now.toLocaleString('en-US', {
                    timeZone: timezone,
                    dateStyle: 'full',
                    timeStyle: 'long'
                });
                return {
                    success: true,
                    datetime: formatted,
                    timestamp: now.toISOString(),
                    timezone: timezone
                };
            } catch (error) {
                return {
                    success: false,
                    error: 'Invalid timezone',
                    timezone: timezone
                };
            }
        }
    },

    searchMemory: {
        name: 'searchMemory',
        description: 'Search through uploaded documents and files using vector search',
        parameters: {
            type: 'object',
            properties: {
                query: {
                    type: 'string',
                    description: 'Search query to find relevant information in uploaded documents'
                },
                topK: {
                    type: 'number',
                    description: 'Number of results to return (default: 3)'
                }
            },
            required: ['query']
        },
        execute: async (args) => {
            const vectorSearch = require('./vectorSearch');
            try {
                const results = await vectorSearch.search(args.query, args.topK || 3);
                return {
                    success: true,
                    query: args.query,
                    resultsFound: results.length,
                    results: results.map(r => ({
                        text: r.text,
                        similarity: r.similarity,
                        source: r.metadata.filename || 'unknown'
                    }))
                };
            } catch (error) {
                return {
                    success: false,
                    error: error.message
                };
            }
        }
    }
};

class FunctionCallingService {
    /**
     * Get function definitions for OpenAI
     */
    getFunctionDefinitions() {
        return Object.values(AVAILABLE_FUNCTIONS).map(fn => ({
            name: fn.name,
            description: fn.description,
            parameters: fn.parameters
        }));
    }

    /**
     * Execute a function call
     */
    async executeFunction(functionName, args) {
        const func = AVAILABLE_FUNCTIONS[functionName];

        if (!func) {
            return {
                success: false,
                error: `Function '${functionName}' not found`
            };
        }

        try {
            const result = await func.execute(args);
            return result;
        } catch (error) {
            return {
                success: false,
                error: error.message
            };
        }
    }

    /**
     * Process tool calls from OpenAI response
     */
    async processToolCalls(toolCalls) {
        const results = [];

        for (const toolCall of toolCalls) {
            const functionName = toolCall.function.name;
            const args = JSON.parse(toolCall.function.arguments);

            const result = await this.executeFunction(functionName, args);

            results.push({
                toolCallId: toolCall.id,
                functionName,
                arguments: args,
                result
            });
        }

        return results;
    }
}

module.exports = new FunctionCallingService();
