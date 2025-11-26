from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALS
from pyspark.ml.evaluation import RegressionEvaluator

# Initialize Spark Session
spark = SparkSession.builder.appName("ProductRecommenderTrain").getOrCreate()

# HDFS Paths (Connecting to your local Hadoop)
RATINGS_PATH = "hdfs://localhost:9000/project/input/ratings.csv"
MODEL_PATH = "hdfs://localhost:9000/project/models/als_model"

print("\n--- 1. Loading Data from HDFS ---")
try:
    ratings = spark.read.csv(RATINGS_PATH, header=True, inferSchema=True)
    (training, test) = ratings.randomSplit([0.8, 0.2])
    print(f"Data loaded successfully. Total ratings: {ratings.count()}")
except Exception as e:
    print(f"Error loading data: {e}")
    spark.stop()
    exit(1)

print("\n--- 2. Training ALS Model ---")
# Setup the ALS algorithm
als = ALS(
    maxIter=5, 
    regParam=0.01, 
    userCol="userId", 
    itemCol="productId", 
    ratingCol="rating",
    coldStartStrategy="drop"
)
model = als.fit(training)

print("\n--- 3. Evaluating Model ---")
predictions = model.transform(test)
evaluator = RegressionEvaluator(metricName="rmse", labelCol="rating", predictionCol="prediction")
rmse = evaluator.evaluate(predictions)
print(f"Model Accuracy (RMSE): {rmse}")

print(f"\n--- 4. Saving Model to {MODEL_PATH} ---")
model.write().overwrite().save(MODEL_PATH)

print("Training Complete! Model saved to HDFS.\n")
spark.stop()