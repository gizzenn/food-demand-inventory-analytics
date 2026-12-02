import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "database": os.getenv("DB_NAME", "food_analytics"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "")
}

def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def test_connection():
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

        cursor.close()
        connection.close()

    except Exception as e:
        print("Koneksi gagal:", e)


if __name__ == "__main__":
    test_connection()