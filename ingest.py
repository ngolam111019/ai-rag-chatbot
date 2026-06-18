import os
from dotenv import load_dotenv

# 1. Thư viện để đọc file
from langchain_community.document_loaders import TextLoader
# 2. Thư viện để cắt nhỏ văn bản
from langchain_text_splitters import RecursiveCharacterTextSplitter
# 3. Thư viện để biến chữ thành số (Embeddings) của Google
from langchain_google_genai import GoogleGenerativeAIEmbeddings
# 4. Thư viện Vector Database (ChromaDB)
from langchain_community.vectorstores import Chroma

# Load API key từ file .env
load_dotenv()

def main():
    print("--- BƯỚC 1: ĐỌC DỮ LIỆU ---")
    # Tưởng tượng bước này giống như anh dùng fs.readFile() trong NodeJS
    loader = TextLoader("sample_data.txt", encoding="utf-8")
    documents = loader.load()
    print(f"Đã đọc file. Độ dài: {len(documents[0].page_content)} ký tự.")

    print("\n--- BƯỚC 2: CẮT NHỎ VĂN BẢN (CHUNKING) ---")
    # Tại sao phải cắt? Vì bộ nhớ ngắn hạn của AI (Context Window) có giới hạn.
    # Ta phải cắt file lớn thành các "Chunk" (khối) nhỏ để nhét vào Database.
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=150,      # Mỗi khối khoảng 150 ký tự
        chunk_overlap=30     # Cho phép các khối gối lặp lại 30 ký tự để câu không bị đứt đoạn.
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Đã cắt tài liệu thành {len(chunks)} khối nhỏ.")
    
    # In thử 2 khối đầu tiên ra xem nó cắt thế nào
    for i, chunk in enumerate(chunks[:2]): 
        print(f"  + Khối {i+1}: {chunk.page_content}")

    print("\n--- BƯỚC 3 & 4: EMBEDDING VÀ LƯU VÀO DATABASE ---")
    # Embedding: Biến chữ thành một dãy số (VD: [0.12, -0.45, ...])
    # Gemini cung cấp model "models/gemini-embedding-2" để làm việc này.
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2")
    
    # Vector DB: Giống MongoDB nhưng thiết kế riêng để tìm kiếm sự tương đồng của các dãy số.
    # ChromaDB sẽ tạo một thư mục 'chroma_db' (như sqlite) ngay trong project của anh để lưu trữ.
    persist_directory = "chroma_db"
    
    print("Đang gọi OpenAI API để mã hóa dữ liệu và lưu Database...")
    db = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    
    print(f"\n✅ THÀNH CÔNG! Dữ liệu đã được lưu vào thư mục '{persist_directory}'")

if __name__ == "__main__":
    main()
