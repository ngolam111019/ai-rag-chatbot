import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

app = FastAPI(title="RAG Fullstack API")

# Thư mục lưu file gốc
DOCS_DIR = "documents"
os.makedirs(DOCS_DIR, exist_ok=True)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------
# KHỞI TẠO AI ENGINE
# ---------------------------------------------------------
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2")
vectorstore = Chroma(persist_directory="chroma_db", embedding_function=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

template = """Bạn là một "Thợ cả" (Master Mechanic) cực kỳ chuyên nghiệp trong ngành sửa chữa ô tô.
Nhiệm vụ của bạn là hỗ trợ thợ máy tra cứu tài liệu sửa chữa (Service Manuals), mã lỗi OBD2, sơ đồ mạch điện, và thông số lực siết.
Luôn trả lời cực kỳ ngắn gọn, đi thẳng vào trọng tâm (Ví dụ: Lực siết bao nhiêu Nm, dây điện màu gì, nguyên nhân mã lỗi là gì) vì thợ đang bận tay dưới gầm xe.
TUYỆT ĐỐI KHÔNG BỊA ĐẶT. Nếu trong tài liệu không có thông số, hãy trả lời: "Tài liệu của hãng hiện tại không có thông số này, anh em kiểm tra kỹ lại nhé!".

Tài liệu Hãng (Context):
{context}

Câu hỏi của thợ: {question}
Thợ cả trả lời:"""
custom_rag_prompt = PromptTemplate.from_template(template)

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | custom_rag_prompt
    | llm
    | StrOutputParser()
)

# ---------------------------------------------------------
# ĐỊNH NGHĨA CÁC API ENDPOINTS
# ---------------------------------------------------------

security = HTTPBasic()

def authenticate_admin(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "admin" or credentials.password != "admin123":
        raise HTTPException(
            status_code=401,
            detail="Sai Username hoặc Password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

class ChatRequest(BaseModel):
    question: str

@app.post("/api/chat")
def chat_with_bot(req: ChatRequest):
    try:
        answer = rag_chain.invoke(req.question)
        return {"status": "success", "answer": answer}
    except Exception as e:
        error_str = str(e)
        print("🔥 [LỖI HỆ THỐNG]:", error_str) # Log lỗi gốc ra Terminal cho Admin xem
        
        friendly_message = "Xin lỗi anh em, hệ thống AI đang gặp sự cố kỹ thuật không mong muốn. Vui lòng thử lại sau vài phút."
        
        if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
            friendly_message = "⚠️ Căng quá! Hiện tại hệ thống AI đang bị quá tải lượng truy cập hoặc hết lượt xài miễn phí của Google. Anh em vui lòng đợi một chút rồi hỏi lại, hoặc báo Admin nạp thêm đạn (đổi API Key) nhé!"
        elif "400" in error_str or "API_KEY_INVALID" in error_str or "expired" in error_str.lower() or "404" in error_str:
            friendly_message = "⚠️ Lỗi hệ thống: API Key bị từ chối hoặc đã hết hạn. Vui lòng báo Admin kiểm tra lại thiết lập."
            
        return {"status": "error", "message": friendly_message}

@app.get("/api/documents")
def get_documents(admin: str = Depends(authenticate_admin)):
    """Lấy danh sách file đã upload"""
    files = os.listdir(DOCS_DIR)
    return {"status": "success", "files": files}

@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...), admin: str = Depends(authenticate_admin)):
    """Upload file PDF/TXT, cắt nhỏ và lưu vào ChromaDB"""
    try:
        file_path = os.path.join(DOCS_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Parse file
        if file.filename.endswith('.pdf'):
            loader = PyPDFLoader(file_path)
        elif file.filename.endswith('.txt'):
            loader = TextLoader(file_path, encoding='utf-8')
        else:
            os.remove(file_path)
            raise HTTPException(status_code=400, detail="Chỉ hỗ trợ PDF và TXT")
            
        docs = loader.load()
        
        # Chunking
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = text_splitter.split_documents(docs)
        
        # Add to Chroma (Hàm này tự động thêm source vào metadata)
        vectorstore.add_documents(chunks)
        
        return {"status": "success", "message": f"Đã học xong file {file.filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{filename}")
def delete_document(filename: str, admin: str = Depends(authenticate_admin)):
    """Xóa file khỏi ổ cứng và khỏi Database Vector"""
    file_path = os.path.join(DOCS_DIR, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        
        # Xóa khỏi ChromaDB bằng metadata source
        # ChromaDB API: delete(where={"source": "đường_dẫn_file"})
        try:
            vectorstore._collection.delete(where={"source": file_path})
        except Exception as e:
            print("Lỗi khi xóa vector:", e)
            
        return {"status": "success", "message": f"Đã xóa {filename}"}
    raise HTTPException(status_code=404, detail="Không tìm thấy file")

# ---------------------------------------------------------
# PHỤC VỤ FRONTEND (NEXT.JS)
# ---------------------------------------------------------
frontend_out = os.path.join(os.path.dirname(__file__), "frontend", "out")
if os.path.exists(frontend_out):
    print("Serving Frontend from:", frontend_out)
    app.mount("/", StaticFiles(directory=frontend_out, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
