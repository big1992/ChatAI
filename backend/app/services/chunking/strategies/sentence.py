import re
from typing import List, Dict, Any
from ..base import BaseChunkingStrategy, Chunk
from .word import WordChunkingStrategy

try:
    import nltk
    from nltk.tokenize import sent_tokenize
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

class SentenceChunkingStrategy(BaseChunkingStrategy):
    """Chunk by sentences using NLTK or regex fallback"""
    
    def __init__(self, max_chunk_size: int, chunk_overlap: int, encoding_name: str = "cl100k_base"):
        super().__init__(max_chunk_size, chunk_overlap, encoding_name)
        
        # Download NLTK data if needed
        if NLTK_AVAILABLE:
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                try:
                    nltk.download('punkt', quiet=True)
                except:
                    pass

    def chunk(self, text: str) -> List[Chunk]:
        if not NLTK_AVAILABLE:
            # Fallback to word, or regex split? The original code fell back to word if NLTK missing
            # But had regex fallback if sent_tokenize failed.
            # "if not NLTK_AVAILABLE: return self._chunk_by_words(text)"
            word_strategy = WordChunkingStrategy(self.max_chunk_size, self.chunk_overlap)
            return word_strategy.chunk(text)
        
        try:
            sentences = sent_tokenize(text)
        except:
            # Fallback to simple sentence splitting
            sentences = re.split(r'[.!?]+\s+', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        chunk_index = 0
        char_position = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            sentence_tokens = self.count_tokens(sentence)
            
            # Check if adding this sentence exceeds max size
            if current_size + sentence_tokens > self.max_chunk_size and current_chunk:
                # Save current chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append(Chunk(
                    text=chunk_text,
                    start_pos=char_position - len(chunk_text),
                    end_pos=char_position,
                    chunk_index=chunk_index,
                    metadata={
                        "type": "sentence",
                        "sentence_count": len(current_chunk),
                        "token_count": current_size
                    }
                ))
                chunk_index += 1
                
                # Create overlap: keep last few sentences
                overlap_sentences = []
                overlap_size = 0
                for s in reversed(current_chunk):
                    s_tokens = self.count_tokens(s)
                    if overlap_size + s_tokens <= self.chunk_overlap:
                        overlap_sentences.insert(0, s)
                        overlap_size += s_tokens
                    else:
                        break
                
                current_chunk = overlap_sentences
                current_size = overlap_size
            
            current_chunk.append(sentence)
            current_size += sentence_tokens
            # Rough estimation for char position tracking
            char_position += len(sentence) + 1
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append(Chunk(
                text=chunk_text,
                start_pos=char_position - len(chunk_text),
                end_pos=char_position,
                chunk_index=chunk_index,
                metadata={
                    "type": "sentence",
                    "sentence_count": len(current_chunk),
                    "token_count": current_size
                }
            ))
        
        return chunks
