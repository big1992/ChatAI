# FastAPI Backend - Quick Start Guide

## 🚀 การเริ่มต้นใช้งาน

### 1. Setup Python Environment

```bash
cd backend

# สร้าง virtual environment
python -m venv venv

# เปิดใช้งาน (Windows)
venv\Scripts\activate

# ติดตั้ง dependencies
pip install -r requirements.txt
```

### 2. ตั้งค่า Environment

```bash
# สร้างไฟล์ .env
copy .env.example .env

# แก้ไข .env ใส่ API Key
OPENAI_API_KEY=sk-your-actual-key-here
```

### 3. รันเซิร์ฟเวอร์

```bash
# Development mode (auto-reload)
uvicorn main:app --reload --port 3001

# หรือ
python main.py
```

เปิดดู API docs: http://localhost:3001/docs

##  เสร็จสิ้น! 

Backend พร้อมใช้งานที่ port 3001  
Frontend ยังคงใช้ port 3000 เหมือนเดิม

## 📝 หมายเหตุสำคัญ

**ไฟล์ที่เหลือที่ต้องสร้าง:**
- `app/api/routes/files.py` - File upload endpoints
- `app/api/routes/conversations.py` - Conversation endpoints  
- `app/__init__.py` - Package initializer files

ให้แจ้งผมเมื่อพร้อมสร้างไฟล์เหล่านี้ต่อ!
