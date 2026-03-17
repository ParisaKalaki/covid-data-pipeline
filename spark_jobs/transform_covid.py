import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, month, year
from pathlib import Path

# Ensure Spark workers use the same Python interpreter
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Initialize Spark
spark = (
    SparkSession.builder
    .appName("covid_pipeline")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.pyspark.driver.python", sys.executable)
    .getOrCreate()
)

# Paths
PROJECT_ROOT = Path.home() / "projects" / "covid_data_pipeline"
RAW_PATH = str(PROJECT_ROOT / "data" / "us-counties-*.csv")
PROCESSED_PATH = str(PROJECT_ROOT / "data" / "processed" / "all_years")

# Read CSV datasets
df = spark.read.option("header", True).option("inferSchema", True).csv(RAW_PATH)

# Convert date column
df = df.withColumn("date", col("date").cast("date"))

# Filter 2020–2022
df = df.filter((col("date") >= "2020-03-01") & (col("date") <= "2022-12-31"))

# Extract year and month
df = df.withColumn("year", year(col("date")))
df = df.withColumn("month", month(col("date")))

# Random sampling (10%)
df_sampled = df.sample(fraction=0.1, seed=42)

# Repartition for distributed output
OUTPUT_PARTITIONS = 4
df_sampled = df_sampled.repartition(OUTPUT_PARTITIONS)

# Write Parquet partitioned by year
df_sampled.write \
    .mode("overwrite") \
    .partitionBy("year") \
    .parquet(PROCESSED_PATH)

print("✅ Spark processing complete! Data written to:", PROCESSED_PATH)

spark.stop()