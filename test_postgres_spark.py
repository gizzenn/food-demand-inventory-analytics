import os
from pathlib import Path
from dotenv import load_dotenv
from pyspark.sql import SparkSession

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

JDBC_JAR = BASE_DIR / "jars" / "postgresql-42.7.15.jar"

if not JDBC_JAR.exists():
    raise FileNotFoundError(
        f"JDBC Driver tidak ditemukan: {JDBC_JAR}"
    )

spark = (
    SparkSession.builder
    .appName("FoodAnalyticsPostgreSQL")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("========== TEST KONEKSI POSTGRESQL ==========")

jdbc_url = (
    f"jdbc:postgresql://{os.getenv('DB_HOST', 'localhost')}:"
    f"{os.getenv('DB_PORT', '5432')}/"
    f"{os.getenv('DB_NAME', 'food_analytics')}"
)

properties = {
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
    "driver": "org.postgresql.Driver"
}

try:
    df = spark.read.jdbc(
        url=jdbc_url,
        table="dim_meal",
        properties=properties
    )

    print("Koneksi PostgreSQL melalui PySpark berhasil!")
    print("Jumlah data:", df.count())
    df.show(5, truncate=False)

except Exception as e:
    print("Koneksi gagal:", e)

finally:
    spark.stop()