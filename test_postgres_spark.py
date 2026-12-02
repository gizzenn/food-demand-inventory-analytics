
import os
from pathlib import Path

from dotenv import load_dotenv
from pyspark.sql import SparkSession

# ==========================================
# DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

JDBC_JAR = BASE_DIR / "jars" / "postgresql-42.7.15.jar"

if not JDBC_JAR.exists():
    raise FileNotFoundError(
        f"PostgreSQL JDBC Driver tidak ditemukan: {JDBC_JAR}"
    )

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "food_analytics")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError(
        "DB_PASSWORD belum diatur. Periksa file .env."
    )

jdbc_url = f"jdbc:postgresql://{DB_HOST}:{DB_PORT}/{DB_NAME}"

properties = {
    "user": DB_USER,
    "password": DB_PASSWORD,
    "driver": "org.postgresql.Driver"
}


# ==========================================
# JDBC DRIVER CONFIGURATION
# ==========================================

# Memasukkan JDBC JAR ke classpath driver
jar_path = str(JDBC_JAR.resolve())

os.environ["PYSPARK_SUBMIT_ARGS"] = (
    f'--driver-class-path "{jar_path}" pyspark-shell'
)


# ==========================================
# SPARK SESSION
# ==========================================

spark = (
    SparkSession.builder
    .master("local[*]")
    .appName("Test PostgreSQL Connection")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


# ==========================================
# TEST CONNECTION
# ==========================================

print("========== TEST KONEKSI POSTGRESQL ==========")

try:
    df = spark.read.jdbc(
        url=jdbc_url,
        table="dim_meal",
        properties=properties
    )

    print("Koneksi PostgreSQL melalui PySpark berhasil!")
    print("Database:", DB_NAME)
    print("Jumlah data:", df.count())

    print("\nContoh data dim_meal:")
    df.show(5, truncate=False)

except Exception as e:
    print("Koneksi gagal:", e)

finally:
    spark.stop()
    print("\nSparkSession dihentikan.")