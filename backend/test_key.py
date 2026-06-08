from dotenv import load_dotenv
import os
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
print("Key:", api_key[:20] + "..." if api_key else "NOT FOUND")
print("-" * 50)

client = genai.Client(api_key=api_key)

models = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-2.0-flash-001",
    "gemini-2.0-flash-lite",
    "gemma-3-4b-it",
    "gemma-3-12b-it",
]

working = []
for model in models:
    try:
        response = client.models.generate_content(model=model, contents="Say hi")
        print("WORKS  :", model, "->", response.text.strip()[:40])
        working.append(model)
    except Exception as e:
        code = "429" if "429" in str(e) else "503" if "503" in str(e) else "ERR"
        print("FAILED :", model, "->", code, str(e)[:60])

print("-" * 50)
print("Working models:", working)
