import pandas as pd
from pathlib import Path

df = pd.read_csv("data/raw/RAW_recipes.csv")

print("Jumlah kolom:", len(df.columns))
print(df.columns.tolist())

# Lokasi file
DATA_DIR = Path("data/raw")
recipes_path = DATA_DIR / "RAW_recipes.csv"
output_path = DATA_DIR / "food_recipes.txt"

# Membaca CSV
df = pd.read_csv(recipes_path)

# Memeriksa kolom yang tersedia
print("Kolom dataset:")
print(df.columns.tolist())

# Kolom yang dibutuhkan
columns = [
    "id",
    "name",
    "description",
    "ingredients",
    "steps"
]

# Memastikan seluruh kolom tersedia
missing_columns = [col for col in columns if col not in df.columns]

if missing_columns:
    print("\nKolom yang tidak ditemukan:", missing_columns)
    print("Periksa kembali delimiter dan format file CSV.")
    raise SystemExit

# Mengambil kolom yang dibutuhkan
df = df[columns]

# Mengubah data menjadi TXT
with open(output_path, "w", encoding="utf-8") as file:
    for _, row in df.iterrows():
        file.write(f"Recipe ID: {row['id']}\n")
        file.write(f"Name: {row['name']}\n")
        file.write(f"Description: {row['description']}\n")
        file.write(f"Ingredients: {row['ingredients']}\n")
        file.write(f"Steps: {row['steps']}\n")
        file.write("=" * 80 + "\n")

print("\nKonversi berhasil!")
print(f"Jumlah resep: {len(df)}")
print(f"File TXT: {output_path}")