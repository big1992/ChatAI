# Enhanced RAG Implementation - Installation Guide

## Prerequisites

Make sure you have Python 3.8+ and pip installed.

## Installation Steps

### 1. Install New Dependencies

```powershell
cd backend
pip install chromadb==0.4.22 tiktoken==0.5.2 sentence-transformers==2.3.1 rank-bm25==0.2.2 nltk==3.8.1 langdetect==1.0.9 python-magic-bin==0.4.14 filetype==1.2.0
```

Or install from requirements.txt:

```powershell
pip install -r requirements.txt
```

### 2. Download NLTK Data (if needed)

The system will auto-download NLTK punkt data on first run, but you can pre-download:

```python
python -c "import nltk; nltk.download('punkt')"
```

### 3. Optional: Pre-download Cross-Encoder Model

To avoid the first-time download delay when reranking is enabled:

```python
python -c "from sentence_transformers import CrossEncoder; CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"
```

## Configuration

The enhanced RAG features are configured in `backend/app/core/config.py` with these defaults:

```python
# Vector Database
CHROMA_PERSIST_DIR = "./chroma_data"        # Where vectors are stored
COLLECTION_NAME = "chatai_documents"

# Chunking
CHUNKING_STRATEGY = "sentence"              # Options: sentence, paragraph, recursive, word
MAX_CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

# Hybrid Search
ENABLE_HYBRID_SEARCH = True
HYBRID_SEARCH_ALPHA = 0.5                   # 0.0=BM25 only, 1.0=vector only

# Reranking
ENABLE_RERANKING = True
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# Preprocessing
ENABLE_PREPROCESSING = True
CHECK_DUPLICATES = True
MIN_QUALITY_SCORE = 0.3
```

You can adjust these settings to customize behavior.

## Testing

### Quick Test

Run the test script to verify everything works:

```powershell
cd backend
python test_rag.py
```

Expected output shows:
- ✅ Vector database initialized
- ✅ All services loaded
- ✅ Document upload with chunking
- ✅ Enhanced search with scores
- ✅ Test cleanup

### Full Test with Backend

1. **Start the backend** (in first terminal):
   ```powershell
   cd backend
   uvicorn main:app --reload --port 3001
   ```

2. **Start the frontend** (in second terminal):
   ```powershell
   cd frontend
   npm run dev
   ```

3. **Test features**:
   - Upload a document via Knowledge Base UI
   - Ask questions related to the document
   - Check that responses cite sources
   - Verify persistence: restart backend, check documents still exist

## Features Enabled

### 1. Vector Database Persistence (ChromaDB)
- ✅ Vectors persist across restarts
- ✅ Stored in `./chroma_data` directory
- ✅ Automatic loading on startup

### 2. Advanced Chunking
- ✅ Sentence-aware chunking (preserves sentence boundaries)
- ✅ Markdown structure preservation (keeps headers with content)
- ✅ Code-aware chunking (tries to keep functions together)
- ✅ Token counting for accurate sizing

### 3. Hybrid Search (BM25 + Vector)
- ✅ Combines semantic (vector) and keyword (BM25) search
- ✅ Reciprocal Rank Fusion for result merging
- ✅ Configurable weighting (alpha parameter)

### 4. Enhanced Metadata
- ✅ File hash for duplicate detection
- ✅ Language detection
- ✅ Quality scoring
- ✅ Chunk type tracking
- ✅ Upload timestamps

### 5. Query Reranking
- ✅ Cross-encoder reranking for better relevance
- ✅ Returns top-k most relevant after reranking
- ✅ Exposes rerank scores in API response

### 6. Document Preprocessing
- ✅ Text cleaning (whitespace, control chars)
- ✅ Language detection (EN, TH, ZH, JA, KO)
- ✅ Quality assessment (0.0-1.0 score)
- ✅ Duplicate detection via hash

## Troubleshooting

### ChromaDB Issues
If ChromaDB fails to initialize:
```powershell
# Clear existing data and reinstall
rmdir /s /q chroma_data
pip uninstall chromadb -y
pip install chromadb==0.4.22
```

### NLTK Download Errors
If NLTK punkt  download fails:
```python
import nltk
nltk.download('punkt', download_dir='./nltk_data')
```

### Cross-Encoder Memory Issues
If reranking causes memory issues on low-RAM systems:
```python
# In config.py, disable reranking
ENABLE_RERANKING = False
```

### Slow First Request
The first time you upload a document or run a search, it may be slow due to:
- NLTK data download
- Cross-encoder model download
- ChromaDB initialization

Subsequent requests will be fast.

## Performance Notes

- **Chunking**: Sentence-aware is slower than word-based but much better quality
- **Hybrid Search**: Adds ~50-100ms to search time
- **Reranking**: Adds ~100-200ms for top-10 results (worth it for quality)
- **Storage**: ChromaDB uses ~2-3x more disk than raw text

## API Changes

### Upload Response
Now includes additional metadata:
```json
{
  "data": {
    "id": "...",
    "filename": "...",
    "chunksCount": 5,
    "metadata": {
      "language": "en",
      "quality_score": 0.85,
      "file_hash": "..."
    }
  }
}
```

### Search Results
Now includes detailed scores:
```json
{
  "context": [{
    "text": "...",
    "similarity": 0.85,
    "scores": {
      "vector": 0.85,
      "bm25_rank": 2,
      "rrf": 0.0234,
      "rerank": 0.92
    }
  }]
}
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Run test script
3. ✅ Start backend and test via UI
4. ✅ Adjust configuration as needed
5. ✅ Monitor performance and quality
6. ✅ Optionally disable features if not needed

Enjoy your enhanced RAG system! 🚀
