"""
Conversation Storage Service
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from uuid import uuid4
from app.core.config import settings


class ConversationService:
    def __init__(self):
        self.conversations_dir = settings.CONVERSATIONS_DIR
        os.makedirs(self.conversations_dir, exist_ok=True)
    
    async def create_conversation(self) -> Dict[str, Any]:
        """Create a new conversation"""
        conversation_id = str(uuid4())
        conversation = {
            "id": conversation_id,
            "title": "New Conversation",
            "createdAt": datetime.now().isoformat(),
            "updatedAt": datetime.now().isoformat(),
            "messages": []
        }
        
        await self._save_conversation(conversation)
        return conversation
    
    async def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get conversation by ID"""
        filepath = os.path.join(self.conversations_dir, f"{conversation_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    async def get_all_conversations(self) -> List[Dict[str, Any]]:
        """Get all conversations"""
        conversations = []
        
        for filename in os.listdir(self.conversations_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.conversations_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    conv = json.load(f)
                    conversations.append({
                        "id": conv["id"],
                        "title": conv["title"],
                        "createdAt": conv["createdAt"],
                        "updatedAt": conv["updatedAt"],
                        "messageCount": len(conv["messages"])
                    })
        
        # Sort by updated time (newest first)
        conversations.sort(key=lambda x: x["updatedAt"], reverse=True)
        return conversations
    
    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Add message to conversation"""
        conversation = await self.get_conversation(conversation_id)
        
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        conversation["messages"].append(message)
        conversation["updatedAt"] = datetime.now().isoformat()
        
        # Update title if this is the first user message
        if role == "user" and len([m for m in conversation["messages"] if m["role"] == "user"]) == 1:
            title = content[:50] + ("..." if len(content) > 50 else "")
            conversation["title"] = title
        
        await self._save_conversation(conversation)
        return message
    
    async def get_messages(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Get all messages in a conversation"""
        conversation = await self.get_conversation(conversation_id)
        
        if not conversation:
            return []
        
        return conversation["messages"]
    
    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation"""
        filepath = os.path.join(self.conversations_dir, f"{conversation_id}.json")
        
        if not os.path.exists(filepath):
            return False
        
        os.remove(filepath)
        return True
    
    async def _save_conversation(self, conversation: Dict[str, Any]):
        """Save conversation to file"""
        filepath = os.path.join(self.conversations_dir, f"{conversation['id']}.json")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(conversation, f, ensure_ascii=False, indent=2)

    async def clear_all_conversations(self) -> int:
        """Delete all conversations. Returns count of deleted files."""
        count = 0
        for filename in os.listdir(self.conversations_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.conversations_dir, filename)
                try:
                    os.remove(filepath)
                    count += 1
                except Exception as e:
                    print(f"Error deleting conversation {filename}: {e}")
        return count

