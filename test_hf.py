
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

token = os.getenv("HF_TOKEN")
if not token:
    raise RuntimeError("HF_TOKEN is missing from .env")

client = OpenAI(
    base_url=os.getenv("HF_BASE_URL", "https://router.huggingface.co/v1"),
    api_key=token,
    timeout=120,
)

response = client.chat.completions.create(
    model=os.getenv("HF_MODEL", "openai/gpt-oss-20b") + ":cheapest",
    messages=[
        {
            "role": "user",
            "content": "Reply with exactly: BankingPromptOps connection successful."
        }
    ],
    max_tokens=50,
)

print("Connection successful!")
print("Model:", response.model)
print("Response:", response.choices[0].message.content)

if response.usage:
    print("Prompt tokens:", response.usage.prompt_tokens)
    print("Completion tokens:", response.usage.completion_tokens)
