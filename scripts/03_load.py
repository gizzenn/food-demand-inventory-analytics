
import csv
import psycopg2
from psycopg2 import sql
from pathlib import Path

from config.database import get_connection

# Lokasi folder CSV
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"

# Daftar dataset dan nama tabel
datasets = {
    "food_demand_transformed.csv": "stg_food_demand",
    "food_recipes_transformed.csv": "stg_food_recipes",
    "usda_foods_transformed.csv": "stg_usda_foods",
    "usda_nutrients_transformed.csv": "stg_usda_nutrients"
}


def load_dataset(connection, filename, table_name):

    file_path = DATA_DIR / filename

    if not file_path.exists():
        print(f"File tidak ditemukan: {filename}")
        return

    print(f"\nMemuat: {filename}")

    # Membaca nama kolom CSV tanpa Pandas
    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        columns = next(reader)

    with connection:
        with connection.cursor() as cursor:

            # Hapus tabel staging lama
            cursor.execute(
                sql.SQL("DROP TABLE IF EXISTS {}").format(
                    sql.Identifier(table_name)
                )
            )

            # Buat tabel staging dengan tipe TEXT
            column_definitions = sql.SQL(", ").join(
                sql.SQL("{} TEXT").format(sql.Identifier(column))
                for column in columns
            )

            cursor.execute(
                sql.SQL("CREATE TABLE {} ({})").format(
                    sql.Identifier(table_name),
                    column_definitions
                )
            )

            # Query COPY PostgreSQL
            copy_query = sql.SQL("""
                COPY {} ({})
                FROM STDIN
                WITH (
                    FORMAT CSV,
                    HEADER TRUE,
                    NULL ''
                )
            """).format(
                sql.Identifier(table_name),
                sql.SQL(", ").join(
                    sql.Identifier(column)
                    for column in columns
                )
            )

            # Memasukkan CSV secara langsung
            with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
                cursor.copy_expert(
                    copy_query.as_string(connection),
                    file
                )

            # Menghitung jumlah data
            cursor.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(
                    sql.Identifier(table_name)
                )
            )

            total_rows = cursor.fetchone()[0]

    print(f"Berhasil: {table_name}")
    print(f"Jumlah baris: {total_rows:,}")


def main():

    print("========== LOAD DATA ==========")

    connection = get_connection()

    try:
        for filename, table_name in datasets.items():

            try:
                load_dataset(connection, filename, table_name)

            except Exception as error:
                print(f"Gagal memuat {filename}: {error}")

    finally:
        connection.close()

    print("\n========== LOAD SELESAI ==========")


if __name__ == "__main__":
    main()