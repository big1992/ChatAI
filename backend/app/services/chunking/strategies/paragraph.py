import re
from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk
from .sentence import SentenceChunkingStrategy

class ParagraphChunkingStrategy(BaseChunkingStrategy):
    """Chunk by paragraphs (double newlines)"""
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int, encoding_name: str = "cl100k_base"):
        super().__init__(max_chunk_size, chunk_overlap, encoding_name)
        self.sentence_strategy = SentenceChunkingStrategy(max_chunk_size, chunk_overlap, encoding_name)

    def chunk(self, text: str) -> List[Chunk]:
        paragraphs = re.split(r'\n\s*\n', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_index = 0
        char_position = 0
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            para_tokens = self.count_tokens(para)
            
            # If single paragraph is too large, split it by sentences
            if para_tokens > self.max_chunk_size:
                # Recursively chunk this paragraph using sentence strategy
                para_chunks = self.sentence_strategy.chunk(para)
                for pc in para_chunks:
                    pc.chunk_index = chunk_index
                    pc.metadata["type"] = "paragraph_split"
                    chunks.append(pc)
                    chunk_index += 1
                continue
            
            # Check if adding this paragraph exceeds max size
            if current_size + para_tokens > self.max_chunk_size and current_chunk:
                chunk_text = '\n\n'.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    start_pos=char_position - len(chunk_text),
                    end_pos=char_position,
                    chunk_index=chunk_index,
                    metadata={
                        "type": "paragraph",
                        "paragraph_count": len(current_chunk),
                        "token_count": current_size
                    }
                ))
                chunk_index += 1
                current_chunk = []
                current_size = 0
            
            current_chunk.append(para)
            current_size += para_tokens
            char_position += len(para) + 2
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = '\n\n'.join(current_chunk)
            chunks.append(Chunk(
                text=chunk_text,
                start_pos=char_position - len(chunk_text),
                end_pos=char_position,
                chunk_index=chunk_index,
                metadata={
                    "type": "paragraph",
                    "paragraph_count": len(current_chunk),
                    "token_count": current_size
                }
            ))
        
        return chunks
