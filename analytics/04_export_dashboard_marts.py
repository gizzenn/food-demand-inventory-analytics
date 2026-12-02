
import os
import sys
from pathlib import Path

# ==========================================
# 1. KONFIGURASI PROJECT
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

from config.database import DB_CONFIG

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql import Window


# ==========================================
# 2. KONFIGURASI DATABASE DAN JDBC
# ==========================================

DB_HOST = DB_CONFIG.get("host", "localhost")
DB_PORT = DB_CONFIG.get("port", "5432")
DB_NAME = DB_CONFIG.get("database", "food_analytics")

DB_URL = f"jdbc:postgresql://{DB_HOST}:{DB_PORT}/{DB_NAME}"

DB_PROPERTIES = {
    "user": DB_CONFIG["user"],
    "password": DB_CONFIG["password"],
    "driver": "org.postgresql.Driver"
}

# Lokasi JDBC Driver
JDBC_JAR = BASE_DIR / "jars" / "postgresql-42.7.15.jar"

if not JDBC_JAR.exists():
    raise FileNotFoundError(
        f"JDBC Driver tidak ditemukan: {JDBC_JAR}"
    )

# Mengatur classpath JDBC sebelum Spark dijalankan
jar_path = str(JDBC_JAR.resolve())

os.environ["PYSPARK_SUBMIT_ARGS"] = (
    f'--driver-class-path "{jar_path}" pyspark-shell'
)


# ==========================================
# 3. MEMULAI SPARK
# ==========================================

spark = (
    SparkSession.builder
    .appName("ExportDashboardMarts")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


def read_postgres(table_name):
    return spark.read.jdbc(
        url=DB_URL,
        table=table_name,
        properties=DB_PROPERTIES
    )


def save_mart(dataframe, table_name):
    print(f"\nMenyimpan tabel: {table_name}")

    # Menghitung jumlah baris sebelum penyimpanan
    total_rows = dataframe.count()

    (
        dataframe.write
        .mode("overwrite")
        .jdbc(
            url=DB_URL,
            table=table_name,
            properties=DB_PROPERTIES
        )
    )

    print(f"Berhasil menyimpan {table_name}")
    print(f"Jumlah baris: {total_rows:,}")


try:

    # ==========================================
    # 4. LOAD DATA
    # ==========================================

    print("\n========== LOAD DATA ==========")

    fact = read_postgres("fact_food_demand")
    dim_week = read_postgres("dim_week")
    dim_center = read_postgres("dim_center")
    dim_meal = read_postgres("dim_meal")

    recipes = read_postgres("dim_recipe")
    usda_nutrients = read_postgres("fact_usda_nutrient")

    # Hanya data train yang memiliki target num_orders
    demand = fact.filter(
        (F.col("data_split") == "train")
        & F.col("num_orders").isNotNull()
    )

    print("Jumlah data demand:", demand.count())


    # ==========================================
    # 5. WEEKLY DEMAND
    # ==========================================

    print("\n========== WEEKLY DEMAND ==========")

    weekly_demand = (
        demand
        .groupBy("week_key")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .orderBy("week_key")
    )

    save_mart(weekly_demand, "mart_weekly_demand")


    # ==========================================
    # 6. CATEGORY DEMAND
    # ==========================================

    print("\n========== CATEGORY DEMAND ==========")

    category_demand = (
        demand
        .join(dim_meal, on="meal_key", how="inner")
        .groupBy("category")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .orderBy(F.desc("total_orders"))
    )

    save_mart(category_demand, "mart_category_demand")


    # ==========================================
    # 7. CUISINE DEMAND
    # ==========================================

    print("\n========== CUISINE DEMAND ==========")

    cuisine_demand = (
        demand
        .join(dim_meal, on="meal_key", how="inner")
        .groupBy("cuisine")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .orderBy(F.desc("total_orders"))
    )

    save_mart(cuisine_demand, "mart_cuisine_demand")


    # ==========================================
    # 8. CENTER DEMAND
    # ==========================================

    print("\n========== CENTER DEMAND ==========")

    center_demand = (
        demand
        .join(dim_center, on="center_key", how="inner")
        .groupBy("center_key")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .orderBy(F.desc("total_orders"))
    )

    save_mart(center_demand, "mart_center_demand")


    # ==========================================
    # 9. PROMOTION IMPACT
    # ==========================================

    print("\n========== PROMOTION IMPACT ==========")

    email_promotion = (
        demand
        .groupBy("emailer_for_promotion")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .withColumn("promotion_type", F.lit("Emailer"))
        .withColumnRenamed(
            "emailer_for_promotion", "promotion_status"
        )
    )

    homepage_promotion = (
        demand
        .groupBy("homepage_featured")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.count("*").alias("total_records")
        )
        .withColumn("promotion_type", F.lit("Homepage"))
        .withColumnRenamed(
            "homepage_featured", "promotion_status"
        )
    )

    promotion_impact = email_promotion.unionByName(
        homepage_promotion
    ).select(
        "promotion_type",
        "promotion_status",
        "total_orders",
        "average_orders",
        "total_records"
    )

    save_mart(promotion_impact, "mart_promotion_impact")


    # ==========================================
    # 10. DISCOUNT ANALYSIS
    # ==========================================

    print("\n========== DISCOUNT ANALYSIS ==========")

    discount_data = (
        demand
        .withColumn(
            "discount_percentage",
            F.when(
                F.col("base_price") > 0,
                (
                    (F.col("base_price") - F.col("checkout_price"))
                    / F.col("base_price")
                ) * 100
            )
        )
        .withColumn(
            "discount_category",
            F.when(
                F.col("discount_percentage").isNull(),
                "Unknown"
            )
            .when(
                F.col("discount_percentage") <= 0,
                "No Discount"
            )
            .when(
                F.col("discount_percentage") <= 10,
                "Low"
            )
            .when(
                F.col("discount_percentage") <= 30,
                "Medium"
            )
            .otherwise("High")
        )
    )

    discount_analysis = (
        discount_data
        .groupBy("discount_category")
        .agg(
            F.sum("num_orders").alias("total_orders"),
            F.avg("num_orders").alias("average_orders"),
            F.avg("discount_percentage").alias(
                "average_discount_percentage"
            ),
            F.count("*").alias("total_records")
        )
        .orderBy("discount_category")
    )

    save_mart(discount_analysis, "mart_discount_analysis")


    # ==========================================
    # 11. TOP 20 INGREDIENTS
    # ==========================================

    print("\n========== TOP INGREDIENTS ==========")

    ingredients = (
        recipes
        .select(
            F.explode(
                F.split(
                    F.lower(F.col("ingredients")),
                    r"\s*\|\s*"
                )
            ).alias("ingredient")
        )
        .withColumn("ingredient", F.trim("ingredient"))
        .filter(
            F.col("ingredient").isNotNull()
            & (F.col("ingredient") != "")
        )
    )

    ingredient_counts = (
        ingredients
        .groupBy("ingredient")
        .agg(
            F.count("*").alias("usage_count")
        )
    )

    window = Window.orderBy(
        F.desc("usage_count"),
        F.asc("ingredient")
    )

    top_ingredients = (
        ingredient_counts
        .withColumn("rank", F.row_number().over(window))
        .filter(F.col("rank") <= 20)
        .select("rank", "ingredient", "usage_count")
        .orderBy("rank")
    )

    save_mart(top_ingredients, "mart_top_ingredients")


    # ==========================================
    # 12. NUTRITION SUMMARY
    # ==========================================

    print("\n========== NUTRITION SUMMARY ==========")

    nutrition_summary = (
        usda_nutrients
        .groupBy("nutrient_name", "unit_name")
        .agg(
            F.count("*").alias("total_records"),
            F.avg("amount").alias("average_amount"),
            F.min("amount").alias("minimum_amount"),
            F.max("amount").alias("maximum_amount")
        )
        .orderBy("nutrient_name", "unit_name")
    )

    save_mart(nutrition_summary, "mart_nutrition_summary")


    # ==========================================
    # 13. VALIDASI HASIL
    # ==========================================

    print("\n========== VALIDASI TABEL MART ==========")

    mart_tables = [
        "mart_weekly_demand",
        "mart_category_demand",
        "mart_cuisine_demand",
        "mart_center_demand",
        "mart_promotion_impact",
        "mart_discount_analysis",
        "mart_top_ingredients",
        "mart_nutrition_summary"
    ]

    for table in mart_tables:
        result = read_postgres(table)
        print(f"{table}: {result.count():,} baris")


    print("\n========== EXPORT SELESAI ==========")

finally:
    spark.stop()
    print("\nSpark Session dihentikan.")
