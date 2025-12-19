import re
from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk
from .word import WordChunkingStrategy

class CodeChunkingStrategy(BaseChunkingStrategy):
    """Chunk code while trying to preserve function/class boundaries"""
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int, encoding_name: str = "cl100k_base"):
        super().__init__(max_chunk_size, chunk_overlap, encoding_name)
        self.word_strategy = WordChunkingStrategy(max_chunk_size, chunk_overlap, encoding_name)

    def chunk(self, text: str) -> List[Chunk]:
        # Split by double newlines (function/class boundaries)
        blocks = re.split(r'\n\s*\n', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_index = 0
        
        for block in blocks:
            block = block.strip()
            if not block:
                continue
            
            block_tokens = self.count_tokens(block)
            
            if current_size + block_tokens > self.max_chunk_size and current_chunk:
                chunk_text = '\n\n'.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    start_pos=0, # Simplified tracking
                    end_pos=len(chunk_text),
                    chunk_index=chunk_index,
                    metadata={
                        "type": "code",
                        "block_count": len(current_chunk),
                        "token_count": current_size
                    }
                ))
                chunk_index += 1
                current_chunk = []
                current_size = 0
            
            current_chunk.append(block)
            current_size += block_tokens
        
        # Add remaining
        if current_chunk:
            chunk_text = '\n\n'.join(current_chunk)
            chunks.append(Chunk(
                text=chunk_text,
                start_pos=0,
                end_pos=len(chunk_text),
                chunk_index=chunk_index,
                metadata={
                    "type": "code",
                    "block_count": len(current_chunk),
                    "token_count": current_size
                }
            ))
        
        return chunks if chunks else self.word_strategy.chunk(text)
