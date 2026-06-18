import os
from dotenv import load_dotenv

from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def main():
    print("Khởi động hệ thống RAG Chatbot...\n")

    # 1. KẾT NỐI LẠI VỚI NÃO BỘ (VECTOR DB)
    # Khai báo lại model embedding giống hệt lúc ingest.py
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-2")
    
    # Trỏ vào thư mục chroma_db đã tạo ra ở Giai đoạn 2
    vectorstore = Chroma(persist_directory="chroma_db", embedding_function=embeddings)
    
    # Biến VectorDB thành một "Retriever" (Bộ máy tìm kiếm). 
    # search_kwargs={"k": 2} nghĩa là: Khi có câu hỏi, tìm ra 2 khúc tài liệu giống nhất.
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})


    # 2. ĐỊNH NGHĨA TÍNH CÁCH (PROMPT TEMPLATE)
    # Đây là câu lệnh gốc ép AI phải làm theo ý mình, không được bịa chuyện.
    # Biến {context} sẽ được tự động điền bằng dữ liệu tìm được từ ChromaDB.
    # Biến {question} sẽ là câu hỏi của User.
    template = """Bạn là một trợ lý AI tư vấn bất động sản chuyên nghiệp.
Hãy dùng đoạn thông tin sau (Context) để trả lời câu hỏi của khách hàng.
Nếu thông tin không có trong đoạn văn, hãy thẳng thắn nói "Tôi không có thông tin về vấn đề này", TUYỆT ĐỐI không được bịa đặt.

Thông tin (Context):
{context}

Câu hỏi của khách: {question}

Câu trả lời:"""

    custom_rag_prompt = PromptTemplate.from_template(template)


    # 3. GỌI BỘ NÃO CHÍNH (LLM)
    # Dùng model gemini-2.5-flash cho rẻ và cực kỳ nhanh
    # temperature=0: Ép AI trả lời nghiêm túc, không sáng tạo, chính xác 100% theo tài liệu.
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)


    # 4. LẮP RÁP DÂY CHUYỀN (RAG CHAIN)
    # Đây là điểm ăn tiền của LangChain (LCEL - LangChain Expression Language)
    # Luồng chạy: Nhận câu hỏi -> Tìm context -> Đưa vào Prompt -> Gửi cho LLM -> Lấy câu trả lời dạng String
    
    def format_docs(docs):
        # Nối các khúc tài liệu tìm được thành một đoạn văn bản dài để nhét vào prompt
        return "\n\n".join(doc.page_content for doc in docs)

    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | custom_rag_prompt
        | llm
        | StrOutputParser()
    )


    # 5. TEST THỰC TẾ
    print("Hệ thống đã sẵn sàng! Gõ 'exit' để thoát.\n")
    while True:
        user_question = input("🧑 Bạn: ")
        if user_question.lower() == 'exit':
            break
            
        print("🤖 AI đang suy nghĩ (Tìm kiếm Database + Gen câu trả lời)...")
        # Gọi RAG chain hoạt động
        response = rag_chain.invoke(user_question)
        print(f"🤖 AI: {response}\n")

if __name__ == "__main__":
    main()
