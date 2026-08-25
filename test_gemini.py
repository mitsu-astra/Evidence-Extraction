import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GOOGLE_AI_KEY"),
    base_url=os.getenv("GOOGLE_AI_BASE_URL")
)
try:
    response = client.chat.completions.create(
        model="gemini-3.6-flash",
        messages=[{"role": "user", "content": "hello"}],
        max_tokens=10
    )
    print("SUCCESS 3.6:", response.choices[0].message.content)
except Exception as e:
    print("FAIL 3.6:", e)
