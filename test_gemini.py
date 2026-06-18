import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings

load_dotenv()

print("Testing Chat Model...")
try:
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash")
    res = llm.invoke("Hello")
    print("Chat Model OK:", res.content)
except Exception as e:
    print("Chat Model Error:", e)

print("\nTesting Embeddings Model text-embedding-004...")
try:
    emb = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    res = emb.embed_query("Hello")
    print("Embeddings 004 OK, length:", len(res))
except Exception as e:
    print("Embeddings 004 Error:", e)

print("\nTesting Embeddings Model embedding-001...")
try:
    emb2 = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    res2 = emb2.embed_query("Hello")
    print("Embeddings 001 OK, length:", len(res2))
except Exception as e:
    print("Embeddings 001 Error:", e)
