from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALSModel
from pyspark.sql.functions import col, explode

spark = SparkSession.builder.appName("ProductRecommenderRun").getOrCreate()

# HDFS Paths
MODEL_PATH = "hdfs://localhost:9000/project/models/als_model"
PRODUCTS_PATH = "hdfs://localhost:9000/project/input/products.csv"

print("\n--- 1. Loading Saved Model ---")
try:
    model = ALSModel.load(MODEL_PATH)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model. Did you run train_model.py? Error: {e}")
    exit(1)

print("\n--- 2. Loading Product Names ---")
products_df = spark.read.csv(PRODUCTS_PATH, header=True, inferSchema=True)

print("\n--- 3. Generating Recommendations ---")
# Get top 3 recommendations for EVERY user
user_recs = model.recommendForAllUsers(3)

print("\n--- 4. Formatting Output ---")
# Explode the results to make them readable (flatten the list)
exploded_recs = user_recs.withColumn("rec", explode("recommendations")) \
    .select("userId", col("rec.productId"), col("rec.rating"))

# Join with Product Names to show names instead of just IDs
final_output = exploded_recs.join(products_df, "productId") \
    .select("userId", "productName", "rating") \
    .orderBy("userId", col("rating").desc())

print("--- Top Recommendations per User ---")
final_output.show(20, truncate=False)

spark.stop()
