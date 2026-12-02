import pandas as pd
import json
from pathlib import Path

# ==========================================
# 1. KONFIGURASI LOKASI DATASET
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"

DEMAND_DIR = RAW_DIR / "Food_Demand_Forecasting"
RECIPES_DIR = RAW_DIR / "Food_Recipes"
USDA_DIR = RAW_DIR / "FoodData_Central_foundation_food_json_2026-10-29"

# ==========================================
# 2. EXTRACT FOOD DEMAND CSV
# ==========================================

print("\n========== FOOD DEMAND FORECASTING ==========")

demand_files = [
    "train.csv",
    "test.csv",
    "meal_info.csv",
    "fulfilment_center_info.csv"
]

demand_data = {}

for filename in demand_files:
    file_path = DEMAND_DIR / filename

    if file_path.exists():
        df = pd.read_csv(file_path)
        demand_data[filename] = df

        print(f"\nFile: {filename}")
        print("Jumlah baris:", len(df))
        print("Jumlah kolom:", len(df.columns))
        print("Kolom:", df.columns.tolist())
    else:
        print(f"\nFile tidak ditemukan: {filename}")

# ==========================================
# 3. EXTRACT FOOD.COM TXT
# ==========================================

print("\n========== FOOD.COM RECIPES ==========")

txt_path = RECIPES_DIR / "food_recipes.txt"

recipe_count = 0
recipe_examples = []

if txt_path.exists():
    with open(txt_path, "r", encoding="utf-8") as file:
        for line in file:
            if line.startswith("Recipe ID:"):
                recipe_count += 1

                if len(recipe_examples) < 3:
                    recipe_examples.append(line.strip())

    print("Jumlah resep:", recipe_count)
    print("Contoh Recipe ID:")

    for recipe in recipe_examples:
        print(recipe)
else:
    print("File food_recipes.txt tidak ditemukan!")

# ==========================================
# 4. EXTRACT USDA JSON
# ==========================================

print("\n========== USDA FOUNDATION FOODS ==========")

json_files = list(USDA_DIR.glob("*.json"))

if not json_files:
    print("File JSON tidak ditemukan di folder USDA!")
else:
    usda_path = json_files[0]

    print("File:", usda_path.name)

    with open(usda_path, "r", encoding="utf-8") as file:
        usda_data = json.load(file)

    foods = usda_data.get("FoundationFoods", [])

    print("Jumlah data makanan:", len(foods))

    if foods:
        print("\nContoh data USDA:")
        print("FDC ID:", foods[0].get("fdcId"))
        print("Nama makanan:", foods[0].get("description"))
        print(
            "Jumlah nutrisi:",
            len(foods[0].get("foodNutrients", []))
        )

print("\n========== EXTRACT SELESAI ==========")
