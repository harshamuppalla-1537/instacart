import os
import psycopg
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

url = os.getenv("DATABASE_URL")

if not url:
    raise SystemExit("DATABASE_URL still isn't loading from .env")

try:
    with psycopg.connect(url) as conn:
        print("Connected to Supabase!")
except Exception as e:
    print("Connection failed:", e)