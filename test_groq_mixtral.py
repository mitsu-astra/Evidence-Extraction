import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("GROQ_BASE_URL")
)
try:
    response = client.chat.completions.create(
        model="mixtral-8x7b-32768",
        messages=[{"role": "user", "content": "hello"}],
        max_tokens=10
    )
    print("SUCCESS MIXTRAL:", response.choices[0].message.content)
except Exception as e:
    print("FAIL MIXTRAL:", e)
