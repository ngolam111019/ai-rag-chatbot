import os
from dotenv import load_dotenv
import google.genai as genai

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print(f"Key loaded: {api_key[:5]}...{api_key[-5:]}" if api_key else "NO KEY")

try:
    client = genai.Client(api_key=api_key)
    print("Available Models:")
    for m in client.models.list():
        print(" -", m.name)
except Exception as e:
    print("Error listing models:", e)
