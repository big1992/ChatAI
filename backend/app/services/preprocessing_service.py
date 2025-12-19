"""
Document Preprocessing Pipeline
Handles text cleaning, language detection, and content extraction
"""

import re
from typing import Dict, Any, Optional
from datetime import datetime
import hashlib

try:
    from langdetect import detect, LangDetectException
    LANGDETECT_AVAILABLE = True
except ImportError:
    LANGDETECT_AVAILABLE = False

try:
    import filetype
    FILETYPE_AVAILABLE = True
except ImportError:
    FILETYPE_AVAILABLE = False


class DocumentPreprocessor:
    """Preprocesses documents before chunking and indexing"""
    
    def __init__(self):
        self.supported_languages = ['en', 'th', 'zh-cn', 'zh-tw', 'ja', 'ko']
    
    def preprocess(
        self,
        text: str,
        filename: str,
        file_content: bytes,
        department: str = "General"
    ) -> Dict[str, Any]:
        """
        Preprocess document and extract metadata
        
        Returns:
            Dict with cleaned text and metadata
        """
        # Calculate file hash for duplicate detection
        file_hash = self._calculate_hash(file_content)
        
        # Detect file type
        detected_type = self._detect_file_type(file_content, filename)
        
        # Clean text
        cleaned_text = self._clean_text(text)
        
        # Detect language
        language = self._detect_language(cleaned_text)
        
        # Extract statistics
        stats = self._calculate_stats(cleaned_text)
        
        # Assess quality
        quality_score = self._assess_quality(cleaned_text, stats)
        
        return {
            "text": cleaned_text,
            "metadata": {
                "filename": filename,
                "department": department,
                "file_hash": file_hash,
                "file_type": detected_type,
                "language": language,
                "char_count": stats["char_count"],
                "word_count": stats["word_count"],
                "line_count": stats["line_count"],
                "quality_score": quality_score,
                "processed_at": datetime.now().isoformat()
            }
        }
    
    def _calculate_hash(self, content: bytes) -> str:
        """Calculate SHA256 hash of file content"""
        return hashlib.sha256(content).hexdigest()
    
    def _detect_file_type(self, content: bytes, filename: str) -> str:
        """Detect actual file type (not just extension)"""
        if FILETYPE_AVAILABLE:
            try:
                kind = filetype.guess(content)
                if kind:
                    return kind.mime
            except:
                pass
        
        # Fallback to extension
        import os
        ext = os.path.splitext(filename)[1].lower()
        mime_types = {
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.json': 'application/json',
            '.csv': 'text/csv',
            '.pdf': 'application/pdf',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg'
        }
        return mime_types.get(ext, 'application/octet-stream')
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        - Remove excessive whitespace
        - Normalize unicode
        - Remove control characters
        - Fix common OCR errors
        """
        # Remove null bytes and control characters
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Normalize whitespace
        text = re.sub(r'[ \t]+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'\n{4,}', '\n\n\n', text)  # Max 3 newlines
        
        # Remove trailing whitespace from lines
        text = '\n'.join(line.rstrip() for line in text.split('\n'))
        
        # Fix common OCR errors (optional, basic)
        # text = text.replace('|', 'I')  # Uncomment if needed
        
        # Normalize quotes
        text = text.replace('"', '"').replace('"', '"')
        text = text.replace(''', "'").replace(''', "'")
        
        return text.strip()
    
    def _detect_language(self, text: str) -> str:
        """Detect text language"""
        if not LANGDETECT_AVAILABLE or not text.strip():
            return "unknown"
        
        try:
            # Use first 1000 chars for detection
            sample = text[:1000]
            lang = detect(sample)
            return lang if lang in self.supported_languages else "other"
        except (LangDetectException, Exception):
            return "unknown"
    
    def _calculate_stats(self, text: str) -> Dict[str, int]:
        """Calculate text statistics"""
        return {
            "char_count": len(text),
            "word_count": len(text.split()),
            "line_count": text.count('\n') + 1,
            "paragraph_count": len(re.findall(r'\n\s*\n', text)) + 1
        }
    
    def _assess_quality(self, text: str, stats: Dict[str, int]) -> float:
        """
        Assess text quality (0.0 - 1.0)
        Based on:
        - Average word length
        - Whitespace ratio
        - Special character ratio
        - Text length
        """
        if stats["char_count"] == 0:
            return 0.0
        
        score = 1.0
        
        # Check average word length (good range: 4-8 chars)
        if stats["word_count"] > 0:
            avg_word_len = stats["char_count"] / stats["word_count"]
            if avg_word_len < 2 or avg_word_len > 15:
                score -= 0.2
        
        # Check whitespace ratio (should be reasonable)
        whitespace_count = text.count(' ') + text.count('\n') + text.count('\t')
        whitespace_ratio = whitespace_count / stats["char_count"]
        if whitespace_ratio > 0.5 or whitespace_ratio < 0.05:
            score -= 0.2
        
        # Check special character ratio
        special_chars = len(re.findall(r'[^a-zA-Z0-9\s\u0E00-\u0E7F]', text))
        special_ratio = special_chars / stats["char_count"]
        if special_ratio > 0.3:
            score -= 0.2
        
        # Check minimum length
        if stats["char_count"] < 50:
            score -= 0.3
        
        # Check for repeated patterns (possible OCR errors)
        if re.search(r'(.{3,})\1{3,}', text):
            score -= 0.1
        
        return max(0.0, min(1.0, score))
    
    def extract_sections(self, text: str, file_type: str) -> Dict[str, Any]:
        """
        Extract structured sections from document
        Useful for better chunking and retrieval
        """
        sections = {}
        
        if file_type in ['text/markdown', '.md']:
            # Extract headers and content
            sections = self._extract_markdown_sections(text)
        elif file_type in ['.py', '.js', '.java']:
            # Extract functions/classes
            sections = self._extract_code_sections(text)
        
        return sections
    
    def _extract_markdown_sections(self, text: str) -> Dict[str, Any]:
        """Extract sections from markdown"""
        sections = {}
        current_header = "Introduction"
        current_content = []
        
        for line in text.split('\n'):
            if re.match(r'^#{1,6}\s+', line):
                # Save previous section
                if current_content:
                    sections[current_header] = '\n'.join(current_content).strip()
                
                # Start new section
                current_header = re.sub(r'^#{1,6}\s+', '', line).strip()
                current_content = []
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_header] = '\n'.join(current_content).strip()
        
        return sections
    
    def _extract_code_sections(self, text: str) -> Dict[str, Any]:
        """Extract functions/classes from code (basic)"""
        sections = {}
        
        # Simple function detection (Python style)
        functions = re.finditer(r'^def\s+(\w+)\s*\([^)]*\):', text, re.MULTILINE)
        for match in functions:
            func_name = match.group(1)
            start = match.start()
            # Find next function or end
            next_match = re.search(r'\n(?=def\s+|class\s+|\Z)', text[start + 1:])
            if next_match:
                end = start + next_match.start() + 1
            else:
                end = len(text)
            
            sections[f"function:{func_name}"] = text[start:end].strip()
        
        return sections
    
    def check_duplicate(self, file_hash: str, existing_hashes: set) -> bool:
        """Check if file is a duplicate"""
        return file_hash in existing_hashes
