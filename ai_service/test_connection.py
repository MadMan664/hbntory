import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).with_name(".env"))

client = OpenAI(
    api_key=os.getenv("AI_API_KEY"),
    base_url=os.getenv("AI_BASE_URL")
)

response = client.responses.create(
    model=os.getenv("AI_MODEL"),
    input="Reply with exactly: AI Connection Successful",
    max_output_tokens=100
)

print(response.output_text)
