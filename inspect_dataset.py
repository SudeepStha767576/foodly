
import pandas as pd
import os

dataset_path = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

files = [
    "food.csv",
    "food_nutrient.csv",
    "nutrient.csv",
    "foundation_food.csv",
    "food_category.csv"
]

for filename in files:

    filepath = os.path.join(dataset_path, filename)

    print("\n" + "=" * 60)
    print("FILE:", filename)
    print("=" * 60)

    data = pd.read_csv(filepath)

    print("\nColumns:")
    print(data.columns.tolist())

    print("\nFirst 3 records:")
    print(data.head(3).to_string(index=False))

    print("\nTotal records:", len(data))
