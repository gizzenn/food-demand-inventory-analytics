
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
    .appName("RecipeNutritionAnalytics")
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


try:
    # ==========================================
    # 4. LOAD DATA WAREHOUSE
    # ==========================================

    print("\n========== LOAD DATA ==========")

    recipes = read_postgres("dim_recipe")
    usda_foods = read_postgres("dim_usda_food")
    usda_nutrients = read_postgres("fact_usda_nutrient")

    print("Jumlah resep:", recipes.count())
    print("Jumlah makanan USDA:", usda_foods.count())
    print("Jumlah data nutrisi:", usda_nutrients.count())


    # ==========================================
    # 5. ANALISIS FOOD RECIPES
    # ==========================================

    print("\n========== ANALISIS FOOD RECIPES ==========")

    # 5.1 Statistik umum resep
    print("\n--- Statistik Umum Resep ---")

    recipes.select(
        F.count("*").alias("total_recipes"),
        F.countDistinct("recipe_key").alias("unique_recipe"),
        F.sum(
            F.when(F.col("name").isNull(), 1).otherwise(0)
        ).alias("missing_name"),
        F.sum(
            F.when(F.col("ingredients").isNull(), 1).otherwise(0)
        ).alias("missing_ingredients"),
        F.sum(
            F.when(F.col("steps").isNull(), 1).otherwise(0)
        ).alias("missing_steps")
    ).show(truncate=False)


    # 5.2 Jumlah bahan dalam setiap resep
    print("\n--- Jumlah Bahan dalam Resep ---")

    recipe_ingredient_count = recipes.withColumn(
        "ingredient_count",
        F.when(
            F.col("ingredients").isNotNull()
            & (F.trim(F.col("ingredients")) != ""),
            F.size(F.split(F.col("ingredients"), r"\s*\|\s*"))
        ).otherwise(0)
    )

    recipe_ingredient_count.select(
        F.avg("ingredient_count").alias("average_ingredients"),
        F.max("ingredient_count").alias("maximum_ingredients"),
        F.min("ingredient_count").alias("minimum_ingredients")
    ).show()


    # 5.3 Bahan yang paling sering digunakan
    print("\n--- Top 20 Bahan Paling Sering Digunakan ---")

    ingredients = (
        recipes
        .select(
            F.explode(
                F.split(F.lower(F.col("ingredients")), r"\s*\|\s*")
            ).alias("ingredient")
        )
        .withColumn("ingredient", F.trim(F.col("ingredient")))
        .filter(
            F.col("ingredient").isNotNull()
            & (F.col("ingredient") != "")
        )
    )

    top_ingredients = (
        ingredients
        .groupBy("ingredient")
        .agg(F.count("*").alias("usage_count"))
        .orderBy(F.desc("usage_count"))
    )

    top_ingredients.show(20, truncate=False)


    # ==========================================
    # 6. ANALISIS USDA FOUNDATION FOODS
    # ==========================================

    print("\n========== ANALISIS USDA FOUNDATION FOODS ==========")

    # 6.1 Statistik umum makanan USDA
    print("\n--- Statistik Makanan USDA ---")

    usda_foods.select(
        F.count("*").alias("total_foods"),
        F.countDistinct("food_key").alias("unique_foods")
    ).show()


    # 6.2 Jumlah data nutrisi per makanan
    print("\n--- Jumlah Nutrien per Makanan ---")

    nutrients_per_food = (
        usda_nutrients
        .groupBy("food_key")
        .agg(
            F.count("*").alias("total_nutrients")
        )
        .orderBy(F.desc("total_nutrients"))
    )

    nutrients_per_food.show(10)


    # 6.3 Nutrien yang paling banyak tersedia
    print("\n--- Nutrien Paling Banyak Tercatat ---")

    nutrient_frequency = (
        usda_nutrients
        .groupBy("nutrient_name", "unit_name")
        .agg(
            F.countDistinct("food_key").alias("food_count")
        )
        .orderBy(F.desc("food_count"))
    )

    nutrient_frequency.show(20, truncate=False)


    # 6.4 Ringkasan kandungan nutrisi tertentu
    print("\n--- Ringkasan Kandungan Nutrisi ---")

    selected_nutrients = [
        "Energy",
        "Protein",
        "Total lipid (fat)",
        "Carbohydrate, by difference",
        "Sodium, Na"
    ]

    selected_summary = (
        usda_nutrients
        .filter(F.col("nutrient_name").isin(selected_nutrients))
        .groupBy("nutrient_name", "unit_name")
        .agg(
            F.count("*").alias("total_records"),
            F.avg("amount").alias("average_amount"),
            F.min("amount").alias("minimum_amount"),
            F.max("amount").alias("maximum_amount")
        )
        .orderBy("nutrient_name")
    )

    selected_summary.show(30, truncate=False)


    # 6.5 Contoh makanan dan kandungan nutrisinya
    print("\n--- Contoh Data Nutrisi Makanan ---")

    usda_nutrition_detail = (
        usda_nutrients
        .join(
            usda_foods.select("food_key", "description"),
            on="food_key",
            how="inner"
        )
    )

    usda_nutrition_detail.select(
        "food_key",
        "description",
        "nutrient_name",
        "amount",
        "unit_name"
    ).show(20, truncate=False)


    # ==========================================
    # 7. SELESAI
    # ==========================================

    print("\n========== ANALISIS SELESAI ==========")

finally:
    spark.stop()
