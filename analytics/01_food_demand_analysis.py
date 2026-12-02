
import os
from pathlib import Path

from dotenv import load_dotenv
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    sum,
    avg,
    count,
    desc
)

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

# Membaca konfigurasi dari file .env
load_dotenv(BASE_DIR / ".env")

# PostgreSQL JDBC Driver
JDBC_JAR = BASE_DIR / "jars" / "postgresql-42.7.15.jar"

if not JDBC_JAR.exists():
    raise FileNotFoundError(
        f"PostgreSQL JDBC Driver tidak ditemukan: {JDBC_JAR}"
    )

# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "food_analytics")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

if not DB_PASSWORD:
    raise ValueError(
        "DB_PASSWORD belum diatur. Periksa file .env."
    )

DB_URL = (
    f"jdbc:postgresql://{DB_HOST}:"
    f"{DB_PORT}/{DB_NAME}"
)

DB_PROPERTIES = {
    "user": DB_USER,
    "password": DB_PASSWORD,
    "driver": "org.postgresql.Driver"
}

# Memasukkan JDBC JAR ke classpath driver
os.environ["PYSPARK_SUBMIT_ARGS"] = (
    f'--driver-class-path "{JDBC_JAR.resolve()}" pyspark-shell'
)


# ==========================================
# 2. MEMBUAT SPARK SESSION
# ==========================================

spark = (
    SparkSession.builder
    .appName("FoodDemandAnalytics")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

print("\n========== FOOD DEMAND ANALYTICS ==========")


# ==========================================
# 3. FUNGSI MEMBACA POSTGRESQL
# ==========================================

def read_table(table_name):
    return spark.read.jdbc(
        url=DB_URL,
        table=table_name,
        properties=DB_PROPERTIES
    )


try:

    # ======================================
    # 4. MEMBACA DATA WAREHOUSE
    # ======================================

    fact = read_table("fact_food_demand")
    dim_week = read_table("dim_week")
    dim_center = read_table("dim_center")
    dim_meal = read_table("dim_meal")

    print("\nData berhasil dibaca dari PostgreSQL")

    print("Jumlah fact:", fact.count())
    print("Jumlah dim_week:", dim_week.count())
    print("Jumlah dim_center:", dim_center.count())
    print("Jumlah dim_meal:", dim_meal.count())


    # ======================================
    # 5. GABUNGKAN DATA
    # ======================================

    food_data = (
        fact
        .filter(
            (col("data_split") == "train") &
            col("num_orders").isNotNull()
        )
        .join(dim_week, "week_key", "left")
        .join(dim_center, "center_key", "left")
        .join(dim_meal, "meal_key", "left")
    )

    print("\n========== DATA GABUNGAN ==========")
    food_data.show(5, truncate=False)


    # ======================================
    # 6. ANALISIS 1: TOTAL PESANAN
    # ======================================

    print("\n========== TOTAL PESANAN ==========")

    total_orders = food_data.agg(
        sum("num_orders").alias("total_orders")
    )

    total_orders.show()


    # ======================================
    # 7. ANALISIS 2: PERMINTAAN PER MINGGU
    # ======================================

    print("\n========== PERMINTAAN PER MINGGU ==========")

    weekly_demand = (
        food_data
        .groupBy("week_key")
        .agg(
            sum("num_orders").alias("total_orders"),
            avg("num_orders").alias("average_orders")
        )
        .orderBy("week_key")
    )

    weekly_demand.show(20, truncate=False)


    # ======================================
    # 8. ANALISIS 3: KATEGORI MAKANAN
    # ======================================

    print("\n========== PERMINTAAN PER KATEGORI ==========")

    category_demand = (
        food_data
        .groupBy("category")
        .agg(
            sum("num_orders").alias("total_orders"),
            avg("num_orders").alias("average_orders"),
            count("*").alias("total_records")
        )
        .orderBy(desc("total_orders"))
    )

    category_demand.show(20, truncate=False)


    # ======================================
    # 9. ANALISIS 4: PERMINTAAN PER CUISINE
    # ======================================

    print("\n========== PERMINTAAN PER CUISINE ==========")

    cuisine_demand = (
        food_data
        .groupBy("cuisine")
        .agg(
            sum("num_orders").alias("total_orders"),
            avg("num_orders").alias("average_orders")
        )
        .orderBy(desc("total_orders"))
    )

    cuisine_demand.show(20, truncate=False)


    # ======================================
    # 10. ANALISIS 5: PERMINTAAN PER CENTER
    # ======================================

    print("\n========== PERMINTAAN PER CENTER ==========")

    center_demand = (
        food_data
        .groupBy("center_key")
        .agg(
            sum("num_orders").alias("total_orders"),
            avg("num_orders").alias("average_orders")
        )
        .orderBy(desc("total_orders"))
    )

    center_demand.show(10, truncate=False)

    print("\n========== ANALISIS SELESAI ==========")


finally:
    spark.stop()
    print("\nSparkSession dihentikan.")
