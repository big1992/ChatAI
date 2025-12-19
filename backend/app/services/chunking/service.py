import re
from typing import List, Literal, Optional, Dict

from .base import Chunk, BaseChunkingStrategy
from .strategies.sentence import SentenceChunkingStrategy
from .strategies.paragraph import ParagraphChunkingStrategy
from .strategies.recursive import RecursiveChunkingStrategy
from .strategies.word import WordChunkingStrategy
from .strategies.code import CodeChunkingStrategy
from .strategies.markdown import MarkdownChunkingStrategy

class ChunkingService:
    """Advanced text chunking with multiple strategies"""
    
    def __init__(
        self,
        strategy: Literal["sentence", "paragraph", "recursive", "word"] = "sentence",
        max_chunk_size: int = 1000,
        min_chunk_size: int = 100,
        chunk_overlap: int = 100,
        encoding_name: str = "cl100k_base"
    ):
        self.strategy_name = strategy
        self.max_chunk_size = max_chunk_size
        self.min_chunk_size = min_chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding_name = encoding_name
        
        # Strategy cache
        self._strategies: Dict[str, BaseChunkingStrategy] = {}

    def _get_strategy(self, name: str) -> BaseChunkingStrategy:
        if name in self._strategies:
            return self._strategies[name]
        
        strategy = None
        if name == "sentence":
            strategy = SentenceChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        elif name == "paragraph":
            strategy = ParagraphChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        elif name == "recursive":
            strategy = RecursiveChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        elif name == "word":
            strategy = WordChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        elif name == "code":
            strategy = CodeChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        elif name == "markdown":
            strategy = MarkdownChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
        else:
            strategy = WordChunkingStrategy(self.max_chunk_size, self.chunk_overlap, self.encoding_name)
            
        self._strategies[name] = strategy
        return strategy

    def chunk_text(
        self,
        text: str,
        file_type: str = "txt",
        preserve_structure: bool = True
    ) -> List[Chunk]:
        """
        Chunk text using the specified strategy
        
        Args:
            text: Text to chunk
            file_type: File extension (used for strategy selection)
            preserve_structure: Whether to preserve markdown/code structure
            
        Returns:
            List of Chunk objects
        """
        # Clean text
        text = self._clean_text(text)
        
        strategy = None
        
        # Select strategy based on file type if preserve_structure is True
        if preserve_structure:
            if file_type in ['.md', '.markdown']:
                strategy = self._get_strategy("markdown")
            elif file_type in ['.py', '.js', '.java', '.cpp', '.c', '.go', '.rs']:
                strategy = self._get_strategy("code")
        
        # Use configured strategy if no structure specific strategy selected
        if not strategy:
            strategy = self._get_strategy(self.strategy_name)
            
        return strategy.chunk(text)
    
    def _clean_text(self, text: str) -> str:
        """Clean excessive whitespace while preserving structure"""
        # Remove multiple spaces (but keep newlines)
        text = re.sub(r' +', ' ', text)
        # Remove more than 3 consecutive newlines
        text = re.sub(r'\n{4,}', '\n\n\n', text)
        return text.strip()
