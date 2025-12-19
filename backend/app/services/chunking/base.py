from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import tiktoken

@dataclass
class Chunk:
    """Represents a text chunk with metadata"""
    text: str
    start_pos: int
    end_pos: int
    chunk_index: int
    metadata: Dict[str, Any]


class BaseChunkingStrategy(ABC):
    """Abstract base class for chunking strategies"""
    
    def __init__(
        self,
        max_chunk_size: int,
        chunk_overlap: int,
        encoding_name: str = "cl100k_base"
    ):
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap
        try:
            self.encoding = tiktoken.get_encoding(encoding_name)
        except:
            self.encoding = None

    @abstractmethod
    def chunk(self, text: str) -> List[Chunk]:
        """Split text into chunks"""
        pass

    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        if self.encoding:
            return len(self.encoding.encode(text))
        else:
            # Fallback: rough estimation (1 token ≈ 4 chars)
            return len(text) // 4
