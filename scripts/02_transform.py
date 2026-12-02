
import pandas as pd
import json
import ast
import csv
from pathlib import Path

# ==========================================
# 1. KONFIGURASI
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

DEMAND_DIR = RAW_DIR / "Food_Demand_Forecasting"
RECIPES_DIR = RAW_DIR / "Food_Recipes"
USDA_DIR = RAW_DIR / "FoodData_Central_foundation_food_json_2026-10-29"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ==========================================
# 2. TRANSFORM FOOD DEMAND
# ==========================================

print("\n========== TRANSFORM FOOD DEMAND ==========")

train = pd.read_csv(DEMAND_DIR / "train.csv")
test = pd.read_csv(DEMAND_DIR / "test.csv")
meal = pd.read_csv(DEMAND_DIR / "meal_info.csv")
center = pd.read_csv(DEMAND_DIR / "fulfilment_center_info.csv")

# Menghapus duplikasi baris identik
train = train.drop_duplicates()
test = test.drop_duplicates()
meal = meal.drop_duplicates()
center = center.drop_duplicates()

# Menggabungkan informasi menu dan fulfillment center
train = train.merge(
    meal,
    on="meal_id",
    how="left",
    validate="many_to_one"
)

train = train.merge(
    center,
    on="center_id",
    how="left",
    validate="many_to_one"
)

test = test.merge(
    meal,
    on="meal_id",
    how="left",
    validate="many_to_one"
)

test = test.merge(
    center,
    on="center_id",
    how="left",
    validate="many_to_one"
)

# Menandai jenis data
train["data_split"] = "train"
test["data_split"] = "test"

# Menyatukan train dan test
demand = pd.concat([train, test], ignore_index=True)

# Konversi tipe data numerik
numeric_columns = [
    "week", "center_id", "meal_id",
    "checkout_price", "base_price",
    "emailer_for_promotion", "homepage_featured",
    "num_orders", "city_code", "region_code", "op_area"
]

for col in numeric_columns:
    if col in demand.columns:
        demand[col] = pd.to_numeric(
            demand[col], errors="coerce"
        )

# Menyimpan hasil
demand.to_csv(
    PROCESSED_DIR / "food_demand_transformed.csv",
    index=False
)

print("Jumlah data:", len(demand))
print("Jumlah missing values:", demand.isnull().sum().sum())
print("Hasil: food_demand_transformed.csv")

# ==========================================
# 3. TRANSFORM FOOD.COM TXT
# ==========================================

print("\n========== TRANSFORM FOOD.COM ==========")

txt_path = RECIPES_DIR / "food_recipes.txt"
recipe_output = PROCESSED_DIR / "food_recipes_transformed.csv"

def parse_list(value):
    try:
        result = ast.literal_eval(value)
        if isinstance(result, list):
            return " | ".join(str(x).strip() for x in result)
    except (ValueError, SyntaxError):
        pass

    return value.strip()

def save_recipe(row, writer):
    if not row.get("id"):
        return False

    writer.writerow({
        "recipe_id": row["id"],
        "name": row.get("name", "").strip(),
        "description": row.get("description", "").strip(),
        "ingredients": parse_list(row.get("ingredients", "")),
        "steps": parse_list(row.get("steps", ""))
    })

    return True

recipe_count = 0
current = {}
field = None

with open(txt_path, "r", encoding="utf-8") as infile, \
     open(recipe_output, "w", encoding="utf-8", newline="") as outfile:

    writer = csv.DictWriter(
        outfile,
        fieldnames=[
            "recipe_id", "name", "description",
            "ingredients", "steps"
        ]
    )

    writer.writeheader()

    for line in infile:
        line = line.rstrip("\n\r")

        if line.startswith("Recipe ID:"):
            if current:
                if save_recipe(current, writer):
                    recipe_count += 1

            current = {
                "id": line.replace("Recipe ID:", "", 1).strip(),
                "name": "",
                "description": "",
                "ingredients": "",
                "steps": ""
            }
            field = None

        elif line.startswith("Name:"):
            current["name"] = line.replace("Name:", "", 1).strip()
            field = "name"

        elif line.startswith("Description:"):
            current["description"] = line.replace(
                "Description:", "", 1
            ).strip()
            field = "description"

        elif line.startswith("Ingredients:"):
            current["ingredients"] = line.replace(
                "Ingredients:", "", 1
            ).strip()
            field = "ingredients"

        elif line.startswith("Steps:"):
            current["steps"] = line.replace(
                "Steps:", "", 1
            ).strip()
            field = "steps"

        elif line.startswith("=" * 10):
            field = None

        elif field == "description":
            current["description"] += "\n" + line

    if current:
        if save_recipe(current, writer):
            recipe_count += 1

print("Jumlah resep:", recipe_count)
print("Hasil: food_recipes_transformed.csv")

# ==========================================
# 4. TRANSFORM USDA JSON
# ==========================================

print("\n========== TRANSFORM USDA ==========")

json_files = list(USDA_DIR.glob("*.json"))

if not json_files:
    raise FileNotFoundError("File JSON USDA tidak ditemukan!")

usda_path = json_files[0]

with open(usda_path, "r", encoding="utf-8") as file:
    usda_data = json.load(file)

foods = usda_data.get("FoundationFoods", [])

food_records = []
nutrient_records = []

for food in foods:
    fdc_id = food.get("fdcId")

    food_records.append({
        "fdc_id": fdc_id,
        "description": food.get("description"),
        "data_type": food.get("dataType"),
        "publication_date": food.get("publicationDate")
    })

    for item in food.get("foodNutrients", []):
        nutrient = item.get("nutrient", {})

        nutrient_records.append({
            "fdc_id": fdc_id,
            "food_description": food.get("description"),
            "nutrient_number": nutrient.get("number"),
            "nutrient_name": nutrient.get("name"),
            "unit_name": nutrient.get("unitName"),
            "amount": item.get("amount")
        })

foods_df = pd.DataFrame(food_records)
nutrients_df = pd.DataFrame(nutrient_records)

foods_df.to_csv(
    PROCESSED_DIR / "usda_foods_transformed.csv",
    index=False
)

nutrients_df.to_csv(
    PROCESSED_DIR / "usda_nutrients_transformed.csv",
    index=False
)

print("Jumlah makanan:", len(foods_df))
print("Jumlah data nutrien:", len(nutrients_df))
print("Hasil: usda_foods_transformed.csv")
print("Hasil: usda_nutrients_transformed.csv")

# ==========================================
# 5. RINGKASAN
# ==========================================

print("\n========== TRANSFORM SELESAI ==========")
print("Semua hasil disimpan di:", PROCESSED_DIR)