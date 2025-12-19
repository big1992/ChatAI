from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk
from .word import WordChunkingStrategy

class RecursiveChunkingStrategy(BaseChunkingStrategy):
    """
    Recursive chunking: try paragraphs first, then sentences, then words
    """
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int, encoding_name: str = "cl100k_base"):
        super().__init__(max_chunk_size, chunk_overlap, encoding_name)
        self.word_strategy = WordChunkingStrategy(max_chunk_size, chunk_overlap, encoding_name)

    def chunk(self, text: str) -> List[Chunk]:
        separators = ['\n\n', '\n', '. ', ' ']
        return self._chunk_recursive_helper(text, separators, 0)
    
    def _chunk_recursive_helper(
        self,
        text: str,
        separators: List[str],
        chunk_index: int
    ) -> List[Chunk]:
        """Helper for recursive chunking"""
        if not separators:
            # Base case: split by characters (or word strategy as fallback)
            # Original code called _chunk_by_words here
            return self.word_strategy.chunk(text)
        
        separator = separators[0]
        remaining_separators = separators[1:]
        
        splits = text.split(separator)
        chunks = []
        current_chunk = []
        current_size = 0
        
        for split in splits:
            split_tokens = self.count_tokens(split)
            
            if split_tokens > self.max_chunk_size:
                # This split is too large, use next separator level
                sub_chunks = self._chunk_recursive_helper(
                    split,
                    remaining_separators,
                    chunk_index
                )
                chunks.extend(sub_chunks)
                chunk_index += len(sub_chunks)
            elif current_size + split_tokens > self.max_chunk_size and current_chunk:
                # Save current chunk
                chunk_text = separator.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    start_pos=0,
                    end_pos=len(chunk_text),
                    chunk_index=chunk_index,
                    metadata={
                        "type": "recursive",
                        "separator": repr(separator),
                        "token_count": current_size
                    }
                ))
                chunk_index += 1
                current_chunk = [split]
                current_size = split_tokens
            else:
                current_chunk.append(split)
                current_size += split_tokens
        
        # Add remaining
        if current_chunk:
            chunk_text = separator.join(current_chunk)
            chunks.append(Chunk(
                text=chunk_text,
                start_pos=0,
                end_pos=len(chunk_text),
                chunk_index=chunk_index,
                metadata={
                    "type": "recursive",
                    "separator": repr(separator),
                    "token_count": current_size
                }
            ))
        
        return chunks
