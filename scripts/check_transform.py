
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

file_path = (
    BASE_DIR / "data" / "processed"
    / "food_demand_transformed.csv"
)

df = pd.read_csv(file_path)

print("Jumlah data:", len(df))

print("\nMissing values setiap kolom:")
print(df.isnull().sum())

print("\nMissing values berdasarkan data_split:")
print(
    df.groupby("data_split")["num_orders"]
    .apply(lambda x: x.isnull().sum())
)

print("\nDistribusi data:")
print(df["data_split"].value_counts())

print("\nContoh data:")
print(df.head())