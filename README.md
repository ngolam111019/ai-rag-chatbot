# AutoFix AI - SaaS Trợ Lý Thợ Cả Ô Tô (RAG System)

Dự án này là một ứng dụng Fullstack ứng dụng **RAG (Retrieval-Augmented Generation)** để làm trợ lý đắc lực cho các Gara ô tô. AI được thiết kế để đọc các tài liệu hướng dẫn sửa chữa (Service Manuals) và cung cấp thông số kỹ thuật, mã lỗi, sơ đồ mạch điện ngay lập tức cho thợ máy.

## 🚀 Tính Năng Nổi Bật
- **Giao diện thợ máy (Chat UI):** Tối ưu hóa Mobile, Dark-mode chống chói và thân thiện với môi trường làm việc tay dính dầu mỡ ở Gara. Tích hợp các nút "Hỏi nhanh".
- **Giao diện Admin:** Quản lý tài liệu (PDF, TXT), tự động chia nhỏ (chunking) và vector hóa vào Database. Có xác thực Basic Auth.
- **Single-Server Deployment:** Frontend Next.js được build tĩnh (Static HTML) và serve trực tiếp thông qua Backend FastAPI, giảm thiểu tối đa tài nguyên và cấu hình server.

## ⚙️ Công Nghệ Sử Dụng
- **Backend:** Python, FastAPI, LangChain, Google GenAI (Gemini 2.5 Flash), ChromaDB.
- **Frontend:** Next.js 14+ (App Router), Tailwind CSS v4, React Markdown.

## 📖 Hướng Dẫn Cài Đặt & Vận Hành (Dành cho Dev/Bảo trì)

### 1. Chuẩn Bị
- Đảm bảo máy chủ đã cài đặt `Python 3.10+` và `Node.js (pnpm)`.
- Cấu hình API Key: Tạo file `.env` ở thư mục gốc và nhập key của bạn.
  ```env
  GOOGLE_API_KEY=your_gemini_api_key_here
  ```

### 2. Cài Đặt Môi Trường
```bash
# Cài đặt thư viện Backend
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn langchain langchain-google-genai langchain-community chromadb pypdf tiktoken python-dotenv python-multipart

# Cài đặt Frontend & Build ra HTML tĩnh
cd frontend
pnpm install
pnpm run build
cd ..
```

### 3. Khởi Động Hệ Thống
Chỉ cần chạy 1 lệnh duy nhất để khởi động cả AI Backend và phục vụ Web Frontend:
```bash
python3 main.py
```
- **Trang dành cho Thợ máy:** `http://localhost:8000/`
- **Trang Quản trị (Admin):** `http://localhost:8000/admin` (Tài khoản: `admin` / Mật khẩu: `admin123`)

## 🛠 Sổ Tay Bảo Trì & Nâng Cấp (Maintenance Guide)

- **Thay đổi giao diện:** Tất cả code Frontend nằm trong thư mục `frontend/`. Sau khi sửa code React, BẮT BUỘC phải chạy lại `pnpm run build` trong thư mục `frontend` để cập nhật ra bản tĩnh, sau đó khởi động lại `main.py`.
- **Cập nhật AI Model:** Vào `main.py`, tìm các tham số `model="gemini-2.5-flash"` và `model="models/gemini-embedding-2"` để đổi sang model mới.
- **Nâng cấp lên Local AI (Chạy Offline):** Nếu muốn bỏ Google API, hãy cài đặt **Ollama**. Thay module `ChatGoogleGenerativeAI` thành `ChatOllama` trong `main.py`.
- **Xử lý sự cố Database (ChromaDB):** Toàn bộ "não bộ" của AI nằm trong thư mục `chroma_db/`. Nếu xảy ra lỗi đồng bộ hoặc muốn reset toàn bộ trí nhớ của AI, hãy xóa thư mục `chroma_db/` và khởi động lại Server.

---
*Dự án được xây dựng với kiến trúc chuẩn để đưa vào Portfolio và triển khai thực tế!*
