"""
Function Calling Service
"""

import json
from typing import List, Dict, Any
from datetime import datetime
import re


class FunctionService:
    def get_function_definitions(self) -> List[Dict[str, Any]]:
        """Get OpenAI function definitions"""
        return [
            {
                "type": "function",
                "function": {
                    "name": "calculator",
                    "description": "Perform mathematical calculations. Supports +, -, *, /, **, sqrt, etc.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "The mathematical expression to evaluate (e.g., '2 + 2', 'sqrt(16)')"
                            }
                        },
                        "required": ["expression"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "getCurrentTime",
                    "description": "Get the current date and time",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                }
            }
        ]
    
    async def process_tool_calls(self, tool_calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process function/tool calls"""
        results = []
        
        for tool_call in tool_calls:
            function_name = tool_call["function"]["name"]
            arguments_str = tool_call["function"]["arguments"]
            
            try:
                arguments = json.loads(arguments_str)
            except json.JSONDecodeError:
                arguments = {}
            
            # Execute function
            if function_name == "calculator":
                result = await self._calculator(arguments.get("expression", ""))
            elif function_name == "getCurrentTime":
                result = await self._get_current_time()
            else:
                result = {"error": f"Unknown function: {function_name}"}
            
            results.append({
                "toolCallId": tool_call["id"],
                "functionName": function_name,
                "result": result
            })
        
        return results
    
    async def _calculator(self, expression: str) -> Dict[str, Any]:
        """Safe calculator function"""
        try:
            # Remove any potentially dangerous characters
            safe_expr = re.sub(r'[^0-9+\-*/().\s]', '', expression)
            
            # Replace common math functions
            safe_expr = safe_expr.replace('sqrt', 'pow')  # Basic replacement
            
            # Evaluate safely
            result = eval(safe_expr, {"__builtins__": {}}, {})
            
            return {
                "expression": expression,
                "result": result
            }
        except Exception as e:
            return {
                "expression": expression,
                "error": str(e)
            }
    
    async def _get_current_time(self) -> Dict[str, Any]:
        """Get current date and time"""
        now = datetime.now()
        return {
            "datetime": now.isoformat(),
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "timezone": "Local"
        }
