from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk

class WordChunkingStrategy(BaseChunkingStrategy):
    """Fallback: simple word-based chunking"""
    
    def chunk(self, text: str) -> List[Chunk]:
        words = text.split()
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_index = 0
        
        for word in words:
            word_size = len(word) + 1
            
            if current_size + word_size > self.max_chunk_size and current_chunk:
                chunk_text = ' '.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    start_pos=0, # Simplifying pos tracking for fallback
                    end_pos=len(chunk_text),
                    chunk_index=chunk_index,
                    metadata={
                        "type": "word",
                        "word_count": len(current_chunk),
                        "token_count": current_size // 4  # rough estimate
                    }
                ))
                chunk_index += 1
                
                # Keep overlap
                overlap_words = current_chunk[-self.chunk_overlap:] if self.chunk_overlap > 0 else []
                current_chunk = overlap_words + [word]
                current_size = sum(len(w) + 1 for w in current_chunk)
            else:
                current_chunk.append(word)
                current_size += word_size
        
        # Add remaining
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(Chunk(
                text=chunk_text,
                start_pos=0,
                end_pos=len(chunk_text),
                chunk_index=chunk_index,
                metadata={
                    "type": "word",
                    "word_count": len(current_chunk),
                    "token_count": current_size // 4
                }
            ))
        
        return chunks
