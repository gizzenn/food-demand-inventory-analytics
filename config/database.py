
import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError(
        "DB_PASSWORD belum diatur. Periksa file .env."
    )

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "database": os.getenv("DB_NAME", "food_analytics"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": DB_PASSWORD
}


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return psycopg2.connect(**DB_CONFIG)


# ==========================================
# TEST CONNECTION
# ==========================================

def test_connection():
    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT current_database(), version();
        """)

        result = cursor.fetchone()

        print("Koneksi PostgreSQL berhasil!")
        print("Database:", result[0])
        print("Versi:", result[1])

    except Exception as e:
        print("Koneksi gagal:", e)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    test_connection()