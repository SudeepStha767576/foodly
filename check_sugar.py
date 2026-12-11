
import pandas as pd
import os

path = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

nutrient = pd.read_csv(os.path.join(path, "nutrient.csv"))

sugar = nutrient[
    nutrient["name"].str.contains("sugar", case=False, na=False)
]

print(sugar[["id", "name", "unit_name"]].to_string(index=False))
