# ChatAI - Production Grade RAG Chat System

**โครงสร้างใหม่: Backend และ Frontend แยกกัน**

## 📁 โครงสร้างโปรเจค

```
ChatAI/
├── backend/              # API Server (Express)
│   ├── src/
│   │   ├── ai/          # AI Services (OpenAI, Vector Search)
│   │   ├── config/      # Configuration
│   │   ├── routes/      # API Routes
│   │   ├── storage/     # Data Storage
│   │   └── utils/       # Utilities
│   ├── uploads/         # Uploaded files
│   ├── conversations/   # Conversation data
│   ├── server.js        # Backend entry point
│   ├── package.json     # Backend dependencies
│   └── .env            # Environment variables
│
├── frontend/            # Client App (Static)
│   ├── css/            # Stylesheets
│   ├── js/             # JavaScript
│   ├── index.html      # Main HTML
│   └── package.json    # Frontend dependencies
│
└── README.md           # This file
```

## 🚀 การติดตั้งและรัน

### Backend (API Server - Port 3001)

```bash
cd backend
npm install
npm run dev
```

### Frontend (Client - Port 3000)

```bash
cd frontend
npm install
npm start
```

## 🔧 Configuration

### Backend (.env)
```
PORT=3001
OPENAI_API_KEY=your_api_key_here
```

### Frontend (js/config.js)
```javascript
const API_BASE_URL = 'http://localhost:3001/api';
```

## 📡 API Endpoints

- **POST** `/api/chat` - Send message
- **GET** `/api/conversations` - List conversations
- **POST** `/api/files/upload` - Upload file
- **GET** `/api/files` - List files
- **DELETE** `/api/files/:id` - Delete file

## 🎯 Features

- ✅ RAG (Retrieval-Augmented Generation)
- ✅ PDF & Image OCR (Client-side)
- ✅ Vector Search with Semantic Similarity
- ✅ Function Calling
- ✅ Conversation Memory
- ✅ Knowledge Base Management
- ✅ Markdown Rendering
- ✅ Real-time Progress Tracking

## 🏗️ Tech Stack

**Backend:**
- Node.js + Express
- OpenAI API
- In-memory Vector Store
- File-based Storage

**Frontend:**
- Vanilla JavaScript
- PDF.js for PDF processing
- Tesseract.js for OCR
- Marked.js for Markdown
- Highlight.js for Code

## 📝 Development

**Backend Development:**
- Auto-restart on changes (nodemon)
- CORS enabled for local development

**Frontend Development:**
- Live reload with http-server
- Hot module replacement ready

## 🌐 Production Deployment

**Backend:**
```bash
cd backend
npm start
```

**Frontend:**
```bash
cd frontend
npm run build
# Deploy dist/ to CDN or static hosting
```

## 📄 License

MIT
