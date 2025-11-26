import random
import csv
import os

# Settings
NUM_USERS = 100
NUM_PRODUCTS = 50
NUM_RATINGS = 5000

# 1. Generate Product Names
products = {}
product_types = ["Laptop", "Mouse", "Keyboard", "Monitor", "Headset", "Webcam", "Chair", "Desk"]
brands = ["TechPro", "GamingX", "OfficeMate", "SuperView", "SoundMax"]

print("Generating Products...")
for i in range(1, NUM_PRODUCTS + 1):
    p_type = random.choice(product_types)
    brand = random.choice(brands)
    products[i] = f"{brand} {p_type} {random.randint(100, 999)}"

# Save Products to CSV
with open("products.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["productId", "productName"])
    for pid, name in products.items():
        writer.writerow([pid, name])

# 2. Generate Ratings
print("Generating Ratings...")
with open("ratings.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["userId", "productId", "rating"])
    
    for _ in range(NUM_RATINGS):
        user_id = random.randint(1, NUM_USERS)
        product_id = random.randint(1, NUM_PRODUCTS)
        # Generate a rating between 1 and 5
        # We bias it so people usually give 3, 4, or 5
        rating = random.choices([1, 2, 3, 4, 5], weights=[1, 1, 3, 4, 3])[0]
        writer.writerow([user_id, product_id, rating])

print(f"Success! Generated data in {os.getcwd()}")