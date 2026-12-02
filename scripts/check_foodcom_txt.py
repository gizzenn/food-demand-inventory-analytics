
from pathlib import Path

file_path = Path("data/raw/food_recipes.txt")

if not file_path.exists():
    print("File TXT tidak ditemukan!")
else:
    with open(file_path, "r", encoding="utf-8") as file:
        content = file.read()

    print("Ukuran file:", round(file_path.stat().st_size / (1024 * 1024), 2), "MB")
    print("Jumlah karakter:", len(content))
    print("Jumlah Recipe ID:", content.count("Recipe ID:"))
    print("Jumlah Name:", content.count("Name:"))

    print("\nContoh 1 resep:")
    print(content[:1500])
