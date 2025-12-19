import re
from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk
from .paragraph import ParagraphChunkingStrategy

class MarkdownChunkingStrategy(BaseChunkingStrategy):
    """Chunk markdown while preserving headers and structure"""
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int, encoding_name: str = "cl100k_base"):
        super().__init__(max_chunk_size, chunk_overlap, encoding_name)
        self.paragraph_strategy = ParagraphChunkingStrategy(max_chunk_size, chunk_overlap, encoding_name)

    def chunk(self, text: str) -> List[Chunk]:
        # Split by headers
        sections = re.split(r'(^#{1,6}\s+.+$)', text, flags=re.MULTILINE)
        
        chunks = []
        current_header = ""
        chunk_index = 0
        
        for i, section in enumerate(sections):
            if re.match(r'^#{1,6}\s+', section):
                # This is a header
                current_header = section.strip()
            else:
                # This is content
                content = section.strip()
                if not content:
                    continue
                
                content_tokens = self.count_tokens(content)
                
                # If content with header is too large, chunk it
                if content_tokens > self.max_chunk_size:
                    content_chunks = self.paragraph_strategy.chunk(content)
                    for cc in content_chunks:
                        cc.metadata["header"] = current_header
                        cc.metadata["type"] = "markdown"
                        cc.chunk_index = chunk_index
                        chunks.append(cc)
                        chunk_index += 1
                else:
                    full_text = f"{current_header}\n\n{content}" if current_header else content
                    chunks.append(Chunk(
                        text=full_text,
                        start_pos=0,
                        end_pos=len(full_text),
                        chunk_index=chunk_index,
                        metadata={
                            "type": "markdown",
                            "header": current_header,
                            "token_count": self.count_tokens(full_text)
                        }
                    ))
                    chunk_index += 1
        
        return chunks if chunks else self.paragraph_strategy.chunk(text)
