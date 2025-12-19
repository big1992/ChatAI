# ChatAI - Production RAG Chat System

**FastAPI Backend + Vanilla JS Frontend**

## 📁 โครงสร้างโปรเจค

```
ChatAI/
├── backend/              # FastAPI Backend (Python)
│   ├── app/
│   │   ├── api/routes/  # API endpoints
│   │   ├── services/    # Business logic
│   │   ├── core/        # Configuration
│   │   └── schemas/     # Pydantic models
│   ├── main.py
│   ├── requirements.txt
│   └── .env
│
├── public/              # Frontend (Vanilla JS)
│   ├── css/
│   ├── js/
│   └── index.html
│
└── README.md
```

## 🚀 Quick Start

### Backend (FastAPI - Port 3001)

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# สร้าง .env
copy .env.example .env
# แก้ไข OPENAI_API_KEY

# รัน
uvicorn main:app --reload --port 3001
```

### Frontend (Port 3000)

Option 1: ใช้ Live Server extension ใน VS Code
Option 2: หรือรันด้วย http-server

```bash
cd public
npx http-server -p 3000
```

## 🎯 Features

✅ **RAG (Retrieval-Augmented Generation)**
- อัปโหลดไฟล์ (PDF, Images, Text)
- Client-side OCR (PDF.js + Tesseract.js)
- Vector search with semantic similarity
- Auto context injection

✅ **Department Management**
- 8 หมวดหมู่: IT, HR, Finance, Marketing, Sales, Operations, Legal, General
- Color-coded badges
- Filter by department
- Search by filename

✅ **Chat Features**
- Markdown rendering
- Syntax highlighting
- Function calling (Calculator, Time)
- Conversation memory
- Progress indicators

✅ **Knowledge Base UI**
- Document list with metadata
- Search & filter
- Delete management
- Real-time stats

## 📡 API Documentation

เมื่อรัน backend แล้ว เปิดดูได้ที่:
- **Swagger UI**: http://localhost:3001/docs
- **ReDoc**: http://localhost:3001/redoc

## 🔧 Tech Stack

**Backend:**
- FastAPI (Python)
- OpenAI API
- scikit-learn (Vector similarity)
- Pydantic (Validation)

**Frontend:**
- Vanilla JavaScript
- PDF.js (PDF processing)
- Tesseract.js (OCR)
- Marked.js (Markdown)
- Highlight.js (Code)

## 📝 Environment Variables

**backend/.env:**
```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
PORT=3001
DEBUG=True
```

## 🎨 Screenshots

### Chat Interface
- Modern dark theme
- RAG-enhanced responses
- Progress tracking

### Knowledge Base
- Department categorization
- Search & filter
- Document management

## 📄 License

MIT
