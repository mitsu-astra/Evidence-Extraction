from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")
try:
    resp = client.chat.completions.create(model="gemini-3.6-flash", messages=[{"role": "user", "content": "hi"}])
    print(resp)
except Exception as e:
    print(e)
