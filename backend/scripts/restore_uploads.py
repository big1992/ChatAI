import asyncio
import os
import sys
import glob

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.services.enhanced_vector_service import EnhancedVectorService
from app.core.config import settings

# Try to import pypdf
try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False
    print("⚠️ pypdf not found. PDF extraction will be limited.")

async def extract_text(file_path: str, file_ext: str) -> str:
    """Extract text content from file"""
    try:
        if file_ext == '.pdf':
            if PYPDF_AVAILABLE:
                text = ""
                reader = PdfReader(file_path)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
            else:
                return "[PDF content - pypdf not available]"
        else:
            # Assume text/md/json
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    except Exception as e:
        print(f"   ❌ Error extracting text from {file_path}: {e}")
        return ""

async def restore_uploads():
    print("♻️  Starting Data Recovery Process...")
    print(f"   Uploads Directory: {settings.UPLOAD_DIR}")
    
    if not os.path.exists(settings.UPLOAD_DIR):
        print("❌ Uploads directory not found!")
        return

    # Initialize Service
    print("   Initializing Vector Service...")
    vector_service = EnhancedVectorService()
    
    # Get all files
    files = glob.glob(os.path.join(settings.UPLOAD_DIR, "*"))
    print(f"   Found {len(files)} files to process.")
    
    success_count = 0
    fail_count = 0
    
    for file_path in files:
        filename = os.path.basename(file_path)
        file_ext = os.path.splitext(filename)[1].lower()
        
        # Skip non-supported files (roughly)
        if file_ext not in settings.SUPPORTED_FILE_TYPES:
            continue
            
        print(f"\n   Processing: {filename}")
        
        # Read file bytes
        file_size = os.path.getsize(file_path)
        with open(file_path, 'rb') as f:
            file_bytes = f.read()
            
        # Extract text
        content = await extract_text(file_path, file_ext)
        if not content.strip():
            print("   ⚠️ No content extracted, skipping.")
            fail_count += 1
            continue
            
        # Infer original filename if possible, otherwise use current
        # Note: We lost the original filename mapping, so we use the stored UUID name
        # or try to make it look nicer if we can. For now, use existing name.
        
        try:
            result = await vector_service.add_document(
                file_id=os.path.splitext(filename)[0], # Remove extension for ID
                filename=filename,
                content=content,
                file_bytes=file_bytes,
                file_size=file_size,
                department="Restored"
            )
            
            if result.get("success"):
                print(f"   ✅ Restored. Chunks: {result.get('chunksCount')}")
                success_count += 1
            else:
                print(f"   ❌ Failed: {result.get('error')}")
                fail_count += 1
                
        except Exception as e:
            print(f"   ❌ Error adding document: {e}")
            fail_count += 1
            
    print("\n" + "="*50)
    print(f"Recovery Complete.")
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {fail_count}")

if __name__ == "__main__":
    asyncio.run(restore_uploads())
