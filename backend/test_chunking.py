import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath('.'))

from app.services.chunking import ChunkingService

def test_chunking_strategies():
    print("🧪 Testing Chunking Strategies\n")
    
    # Test 1: Sentence Strategy
    print("1. Testing Sentence Strategy...")
    service = ChunkingService(strategy="sentence", max_chunk_size=50, chunk_overlap=0)
    text = "Hello world. This is a test. Another sentence here."
    chunks = service.chunk_text(text)
    print(f"   Chunks: {len(chunks)}")
    for i, c in enumerate(chunks):
        print(f"   [{i}] {c.text}")
        
    # Test 2: Code Strategy
    print("\n2. Testing Code Strategy...")
    service = ChunkingService(strategy="code", max_chunk_size=50, chunk_overlap=0)
    code = """
def func1():
    print("Function 1")
    return True

def func2():
    print("Function 2")
    return False
    """
    chunks = service.chunk_text(code, file_type=".py")
    print(f"   Chunks: {len(chunks)}")
    for i, c in enumerate(chunks):
        print(f"   [{i}] {c.text}")

    # Test 3: Markdown Strategy
    print("\n3. Testing Markdown Strategy...")
    service = ChunkingService(strategy="markdown", max_chunk_size=50, chunk_overlap=0)
    md = """
# Header 1
Content 1

# Header 2
Content 2
    """
    chunks = service.chunk_text(md, file_type=".md")
    print(f"   Chunks: {len(chunks)}")
    for i, c in enumerate(chunks):
        print(f"   [{i}] Type: {c.metadata.get('type')}, Header: {c.metadata.get('header')}")
        print(f"       Text: {c.text}")

if __name__ == "__main__":
    test_chunking_strategies()
