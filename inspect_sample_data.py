
import pandas as pd
import os

folder = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

files = [
    "sample_food.csv",
    "acquisition_samples.csv",
    "agricultural_samples.csv",
    "market_acquisition.csv",
    "sub_sample_food.csv",
    "sub_sample_result.csv",
    "input_food.csv",
    "food_portion.csv"
]

for filename in files:
    path = os.path.join(folder, filename)

    print("\n" + "=" * 65)
    print("FILE:", filename)
    print("=" * 65)

    df = pd.read_csv(path, nrows=5, low_memory=False)

    print("Columns:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.to_string(index=False))
