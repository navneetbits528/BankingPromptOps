
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("GROQ_BASE_URL"),
    timeout=120,
)

response = client.chat.completions.create(
    model=os.getenv("GROQ_MODEL"),
    messages=[
        {"role": "user", "content": "Reply exactly: BankingPromptOps connection successful."}
    ],
    max_tokens=100,
)

print("Connection successful!")
print("Model:", response.model)
print("Response:", response.choices[0].message.content)
print("Usage:", response.usage)
