from pyspark.sql import SparkSession
from pyspark.ml.recommendation import ALSModel
from pyspark.sql.functions import col, explode
import argparse
import json
import sys

def main():
    parser = argparse.ArgumentParser(description="Get recommendations for a user.")
    parser.add_argument("--user_id", type=int, help="User ID to get recommendations for", required=False)
    args = parser.parse_args()

    spark = SparkSession.builder.appName("ProductRecommenderRun").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR") # Reduce logging noise

    # HDFS Paths
    MODEL_PATH = "hdfs://localhost:9000/project/models/als_model"
    PRODUCTS_PATH = "hdfs://localhost:9000/project/input/products.csv"

    print("\n--- 1. Loading Saved Model ---")
    try:
        model = ALSModel.load(MODEL_PATH)
        print("Model loaded successfully.")
    except Exception as e:
        print(f"Error loading model. Did you run train_model.py? Error: {e}", file=sys.stderr)
        sys.exit(1)

    print("\n--- 2. Loading Product Names ---")
    products_df = spark.read.csv(PRODUCTS_PATH, header=True, inferSchema=True)

    print("\n--- 3. Generating Recommendations ---")
    
    if args.user_id is not None:
        # Generate recommendations for a specific user
        # Create a dataframe with the single user
        user_df = spark.createDataFrame([(args.user_id,)], ["userId"])
        
        # Get top 10 recommendations for this user
        user_recs = model.recommendForUserSubset(user_df, 10)
    else:
        # Get top 3 recommendations for EVERY user (legacy mode)
        user_recs = model.recommendForAllUsers(3)

    print("\n--- 4. Formatting Output ---")
    # Explode the results to make them readable (flatten the list)
    exploded_recs = user_recs.withColumn("rec", explode("recommendations")) \
        .select("userId", col("rec.productId"), col("rec.rating"))

    # Join with Product Names to show names instead of just IDs
    final_output = exploded_recs.join(products_df, "productId") \
        .select("userId", "productName", "rating") \
        .orderBy("userId", col("rating").desc())

    if args.user_id is not None:
        # Collect results and print as JSON
        results = final_output.collect()
        output_list = []
        for row in results:
            output_list.append({
                "productName": row["productName"],
                "rating": row["rating"]
            })
        
        # Print the JSON with the marker
        print(f"JSON_OUTPUT: {json.dumps(output_list)}")
    else:
        print("--- Top Recommendations per User ---")
        final_output.show(20, truncate=False)

    spark.stop()

if __name__ == "__main__":
    main()
