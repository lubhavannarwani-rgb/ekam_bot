
import os
from dotenv import load_dotenv
from openai import OpenAI
import psycopg

# Step 1: Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")


# Step 2: Check environment variables
print("\n--- ENVIRONMENT CHECK ---")

if DATABASE_URL and LLM_API_KEY and LLM_BASE_URL and LLM_MODEL:
    print("[OK] Environment variables found")
else:
    print("[FAIL] Missing environment variables")


# Step 3: Check PostgreSQL connection
print("\n--- DATABASE CHECK ---")

try:
    conn = psycopg.connect(DATABASE_URL)

    cur = conn.cursor()
    cur.execute("SELECT current_database(), current_user")

    result = cur.fetchone()

    print("[OK] PostgreSQL connected")
    print("Database:", result[0])
    print("User:", result[1])

    cur.close()
    conn.close()

except Exception as e:
    print("[FAIL] Database connection failed:", e)


# Step 4: Check Groq connection
print("\n--- Gemini API CHECK ---")

try:
    client = OpenAI(
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL
    )

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "user", "content": "Reply only with OK"}
        ],
        max_tokens=20
    )

    print("[OK] Gemini API connected")
    print("Response:", response.choices[0].message.content)

except Exception as e:
    print("[FAIL] Gemini API connection failed:", e)
