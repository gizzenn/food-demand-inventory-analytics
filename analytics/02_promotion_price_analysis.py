
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    sum,
    avg,
    count,
    round,
    desc,
    when
)

# ==========================================
# 1. KONFIGURASI
# ==========================================

DB_URL = "jdbc:postgresql://localhost:5432/food_analytics"

DB_PROPERTIES = {
    "user": "postgres",
    "password": "Ramya_01",
    "driver": "org.postgresql.Driver"
}

# ==========================================
# 2. SPARK SESSION
# ==========================================

spark = (
    SparkSession.builder
    .appName("FoodPromotionPriceAnalysis")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


def read_table(table_name):
    return spark.read.jdbc(
        url=DB_URL,
        table=table_name,
        properties=DB_PROPERTIES
    )


try:
    print("\n========== PROMOTION & PRICE ANALYSIS ==========")

    # ======================================
    # 3. MEMBACA DATA
    # ======================================

    fact = read_table("fact_food_demand")

    food_data = (
        fact
        .filter(
            (col("data_split") == "train") &
            col("num_orders").isNotNull()
        )
        .withColumn(
            "discount_percentage",
            when(
                col("base_price") > 0,
                (
                    (col("base_price") - col("checkout_price"))
                    / col("base_price")
                ) * 100
            )
        )
    )

    # ======================================
    # 4. ANALISIS PROMOSI EMAIL
    # ======================================

    print("\n========== EMAIL PROMOTION ==========")

    email_analysis = (
        food_data
        .groupBy("emailer_for_promotion")
        .agg(
            count("*").alias("total_records"),
            sum("num_orders").alias("total_orders"),
            round(avg("num_orders"), 2).alias("average_orders"),
            round(avg("discount_percentage"), 2)
            .alias("average_discount_pct")
        )
        .orderBy("emailer_for_promotion")
    )

    email_analysis.show(truncate=False)

    # ======================================
    # 5. ANALISIS HOMEPAGE FEATURED
    # ======================================

    print("\n========== HOMEPAGE FEATURED ==========")

    homepage_analysis = (
        food_data
        .groupBy("homepage_featured")
        .agg(
            count("*").alias("total_records"),
            sum("num_orders").alias("total_orders"),
            round(avg("num_orders"), 2).alias("average_orders"),
            round(avg("discount_percentage"), 2)
            .alias("average_discount_pct")
        )
        .orderBy("homepage_featured")
    )

    homepage_analysis.show(truncate=False)

    # ======================================
    # 6. ANALISIS BERDASARKAN DISKON
    # ======================================

    print("\n========== DISCOUNT ANALYSIS ==========")

    discount_analysis = (
        food_data
        .withColumn(
            "discount_category",
            when(col("discount_percentage") <= 0, "No Discount")
            .when(col("discount_percentage") <= 10, "Low Discount")
            .when(col("discount_percentage") <= 30, "Medium Discount")
            .otherwise("High Discount")
        )
        .groupBy("discount_category")
        .agg(
            count("*").alias("total_records"),
            sum("num_orders").alias("total_orders"),
            round(avg("num_orders"), 2).alias("average_orders")
        )
        .orderBy("discount_category")
    )

    discount_analysis.show(truncate=False)

    # ======================================
    # 7. ANALISIS PROMOSI PER KATEGORI
    # ======================================

    print("\n========== PROMOTION BY CATEGORY ==========")

    dim_meal = read_table("dim_meal")

    category_promotion = (
        food_data
        .join(dim_meal, "meal_key", "left")
        .groupBy("category", "emailer_for_promotion")
        .agg(
            count("*").alias("total_records"),
            sum("num_orders").alias("total_orders"),
            round(avg("num_orders"), 2).alias("average_orders")
        )
        .orderBy("category", "emailer_for_promotion")
    )

    category_promotion.show(30, truncate=False)

    print("\n========== ANALISIS PROMOSI DAN HARGA SELESAI ==========")

finally:
    spark.stop()