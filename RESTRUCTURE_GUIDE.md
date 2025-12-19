# ChatAI - แบ่ง Backend/Frontend

ผมได้เตรียมโครงสร้างการแบ่ง Backend และ Frontend แยกกันแล้ว แต่เนื่องจาก gitignore บล็อก ผมจะสร้างเป็น guide แทน

## 📋 คำแนะนำการแบ่งโปรเจค

### ขั้นตอนที่ 1: สร้างโครงสร้างโฟลเดอร์

```powershell
# สร้างโฟลเดอร์
mkdir backend, frontend

# คัดลอกไฟล์ Backend
xcopy /E /I /Y src backend\src
copy server.js backend\server.js
copy .env backend\.env
copy .gitignore backend\.gitignore

# คัดลอกไฟล์ Frontend  
xcopy /E /I /Y public frontend
```

### ขั้นตอนที่ 2: สร้าง Backend package.json

สร้างไฟล์ `backend/package.json`:

```json
{
  "name": "chatai-backend",
  "version": "1.0.0",
  "description": "ChatAI Backend API Server",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "node --watch server.js"
  },
  "dependencies": {
    "express": "^4.18.2",
    "openai": "^4.20.1",
    "dotenv": "^16.3.1",
    "cors": "^2.8.5",
    "multer": "^1.4.5-lts.1",
    "uuid": "^9.0.1",
    "pdf-parse": "^1.1.1"
  }
}
```

### ขั้นตอนที่ 3: แก้ไข Backend server.js

ลบส่วน static file serving และเปลี่ยน port:

```javascript
// backend/server.js
// ลบบรรทัดนี้:
// app.use(express.static('public'));

// เปลี่ยน PORT
const PORT = process.env.PORT || 3001;
```

แก้ไข `.env`:
```
PORT=3001
```

### ขั้นตอนที่ 4: สร้าง Frontend package.json

สร้างไฟล์ `frontend/package.json`:

```json
{
  "name": "chatai-frontend",
  "version": "1.0.0",
  "description": "ChatAI Frontend Client",
  "scripts": {
    "start": "http-server -p 3000 -c-1",
    "build": "echo 'No build step required for vanilla JS'"
  },
  "devDependencies": {
    "http-server": "^14.1.1"
  }
}
```

### ขั้นตอนที่ 5: สร้าง Frontend config

สร้างไฟล์ `frontend/js/config.js`:

```javascript
// API Configuration
const API_BASE_URL = 'http://localhost:3001/api';
```

แก้ไข `frontend/js/app.js`:

```javascript
class ChatApp {
    constructor() {
        this.currentConversationId = null;
        this.apiBase = window.API_BASE_URL || '/api'; // ใช้ config
        this.init();
    }
    // ...
}
```

เพิ่มใน `frontend/index.html` ก่อน `app.js`:

```html
<script src="/js/config.js"></script>
<script src="/js/components.js"></script>
<script src="/js/app.js"></script>
```

### ขั้นตอนที่ 6: ติดตั้งและรัน

**Backend:**
```powershell
cd backend
npm install
npm run dev
# Running on http://localhost:3001
```

**Frontend (Terminal ใหม่):**
```powershell
cd frontend
npm install
npm start
# Running on http://localhost:3000
```

### ขั้นตอนที่ 7: ทดสอบ

1. เปิด http://localhost:3000
2. ระบบจะเรียก API ที่ http://localhost:3001
3. CORS ถูกเปิดใช้งานอยู่แล้ว ไม่มีปัญหา

## 🎯 ข้อดีของการแบ่ง

1. **Development แยกกัน**: พัฒนา Backend/Frontend แยกอิสระ
2. **Deployment ยืดหยุ่น**: Deploy แยกกันได้ (Backend → Server, Frontend → CDN)
3. **Scaling ง่าย**: Scale แต่ละส่วนตามความต้องการ
4. **Team Work**: ทีมทำงานแยกกันได้ชัดเจน
5. **Security**: API key ไม่โดน expose ใน frontend

## 📦 Production Deployment

**Backend:**
- Deploy ไป VPS/Cloud (DigitalOcean, AWS, etc.)
- ใช้ PM2 หรือ Docker
- เปิด port 3001 (หรือใช้ reverse proxy)

**Frontend:**
- Build static files → Deploy ไป Vercel/Netlify/GitHub Pages
- Update `API_BASE_URL` เป็น production URL
- ใช้ environment variables

## 🔒 Environment Variables

**Backend (.env):**
```env
PORT=3001
OPENAI_API_KEY=your_key_here
NODE_ENV=production
```

**Frontend (config.js):**
```javascript
const API_BASE_URL = process.env.NODE_ENV === 'production' 
  ? 'https://api.yourdom ain.com/api' 
  : 'http://localhost:3001/api';
```

ต้องการให้ผมช่วยสร้างไฟล์เหล่านี้ให้หรือไม่ครับ?
