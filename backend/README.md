# ChatAI - FastAPI Backend

## 🚀 Quick Start

### 1. สร้าง Virtual Environment

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. ติดตั้ง Dependencies

```bash
pip install -r requirements.txt
```

### 3. ตั้งค่า Environment Variables

สร้างไฟล์ `.env`:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
PORT=3001
DEBUG=True
```

### 4. รันเซิร์ฟเวอร์

```bash
# Development (auto-reload)
uvicorn main:app --reload --port 3001

# หรือ
python main.py
```

## 📁 โครงสร้างโปรเจค

```
backend/
├── main.py                 # FastAPI app entry point
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── chat.py    # Chat endpoints
│   │       ├── files.py   # File upload endpoints
│   │       └── conversations.py  # Conversation management
│   │
│   ├── core/
│   │   └── config.py      # App configuration
│   │
│   ├── schemas/
│   │   └── __init__.py    # Pydantic schemas
│   │
│   ├── services/
│   │   ├── chat_service.py         # OpenAI integration
│   │   ├── vector_service.py       # Vector search
│   │   ├── function_service.py     # Function calling
│   │   └── conversation_service.py # Storage
│   │
│   └── utils/
│       └── helpers.py     # Utility functions
│
├── uploads/              # Uploaded files
└── conversations/        # Conversation data
```

## 📡 API Endpoints

### Chat
- **POST** `/api/chat` - Send message

### Files
- **POST** `/api/files/upload` - Upload file
- **GET** `/api/files` - List files
- **GET** `/api/files/search` - Search documents
- **DELETE** `/api/files/{id}` - Delete file

### Conversations
- **GET** `/api/conversations` - List conversations
- **GET** `/api/conversations/{id}` - Get conversation
- **DELETE** `/api/conversations/{id}` - Delete conversation

### System
- **GET** `/health` - Health check
- **GET** `/docs` - API documentation (Swagger)
- **GET** `/redoc` - API documentation (ReDoc)

## 🎯 Features

✅ **FastAPI** - Modern, high-performance Python framework  
✅ **Async/Await** - Asynchronous request handling  
✅ **Type Safety** - Pydantic validation  
✅ **Auto Documentation** - Interactive API docs (/docs)  
✅ **RAG** - Retrieval-Augmented Generation  
✅ **Vector Search** - Semantic similarity search  
✅ **Function Calling** - OpenAI function tools  
✅ **CORS** - Cross-origin support for frontend  

## 🔧 Development

### Install Dev Dependencies

```bash
pip install pytest pytest-asyncio httpx black flake8
```

### Run Tests

```bash
pytest
```

### Format Code

```bash
black app/ main.py
```

### Lint

```bash
flake8 app/ main.py
```

## 📦 Production Deployment

### Using Uvicorn

```bash
uvicorn main:app --host 0.0.0.0 --port 3001 --workers 4
```

### Using Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3001"]
```

### Using Gunicorn + Uvicorn Workers

```bash
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:3001
```

## 🌐 Frontend Integration

Frontend ต้องเรียก API ที่:
```
http://localhost:3001/api
```

อัปเดต `frontend/js/config.js`:
```javascript
const API_BASE_URL = 'http://localhost:3001/api';
```

## 📝 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API Key | Required |
| `OPENAI_MODEL` | OpenAI Model | gpt-4o-mini |
| `EMBEDDING_MODEL` | Embedding Model | text-embedding-3-small |
| `PORT` | Server Port | 3001 |
| `DEBUG` | Debug Mode | True |
| `MAX_FILE_SIZE` | Max Upload Size | 10MB |

## 🔒 Security

- API key ไม่โดน expose ใน frontend
- CORS configuration สำหรับ production
- File upload validation
- Request size limits

## 📚 Documentation

เข้าดู API documentation ที่:
- Swagger UI: http://localhost:3001/docs
- ReDoc: http://localhost:3001/redoc

## ⚡ Performance

FastAPI provides:
- **High Performance** - เทียบเท่า NodeJS และ Go
- **Async Support** - Non-blocking I/O
- **Auto Validation** - Type checking ทุก request
- **Dependency Injection** -  Clean architecture

## 🎓 Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [Pydantic](https://docs.pydantic.dev/)
