"""Settings, read from environment variables or from the .env file."""
import os

from dotenv import load_dotenv

HERE = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(HERE, ".env"))

DATABASE_URL = os.getenv("DATABASE_URL",
                         "sqlite:///" + os.path.join(HERE, "hbntory.db"))
PRODUCT_API_URL = os.getenv("PRODUCT_API_URL", "http://localhost:5001")
SECRET_KEY = os.getenv("SECRET_KEY") or os.urandom(24).hex()
