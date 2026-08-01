##This file contains information related to supabase and groq client information
# database/connection.py
import os
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from groq import Groq
from dotenv import load_dotenv

load_dotenv()  # local .env se, Codespace mein skip hoga

# Supabase — UPPERCASE names (GitHub Secrets se match)
DB_USER  = os.getenv("DB_USER")   # USER nahi — reserved hai!
PASSWORD = quote_plus(os.getenv("PASSWORD"))
HOST     = os.getenv("HOST")
PORT     = os.getenv("PORT")
DBNAME   = os.getenv("DBNAME")

DATABASE_URL = (
    f"postgresql+psycopg2://{DB_USER}:{PASSWORD}"
    f"@{HOST}:{PORT}/{DBNAME}?sslmode=require"
)

engine = create_engine(DATABASE_URL)

# Connection test
try:
    with engine.connect() as connection:
        print("Supabase connection successful!")
except Exception as e:
    print(f"Connection failed: {e}")

# Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
