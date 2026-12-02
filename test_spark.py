from pyspark.sql import SparkSession

# Membuat Spark Session
spark = (
    SparkSession.builder
    .appName("FoodAnalytics")
    .master("local[*]")
    .getOrCreate()
)

print("================================")
print("SPARK BERHASIL DIJALANKAN")
print("================================")
print("Spark Version:", spark.version)

# Data pengujian
data = [
    (1, "Nasi Goreng", 120),
    (2, "Mie Goreng", 100),
    (3, "Ayam Bakar", 150)
]

columns = ["id", "menu", "orders"]

df = spark.createDataFrame(data, columns)

# Menampilkan data
df.show()

# Menghitung jumlah data
print("Jumlah data:", df.count())

# Menghentikan Spark
spark.stop()