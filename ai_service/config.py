import os
from pathlib import Path

from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent

load_dotenv(Path(__file__).with_name(".env"))

AI_API_KEY = os.getenv("AI_API_KEY")

AI_BASE_URL = os.getenv(
    "AI_BASE_URL",
    "https://api.openai.com/v1"
)

AI_MODEL = os.getenv(
    "AI_MODEL",
    "gpt-5.4-mini"
)

MCP_SERVER_PATH = (
    ROOT / "product_mcp_server" / "server.py"
)

MAX_AGENT_ROUNDS = 8
MAX_OUTPUT_TOKENS = 1200

if not AI_API_KEY:
    raise RuntimeError("AI_API_KEY is missing")

