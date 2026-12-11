

import pandas as pd
import os

base = "dataset/FoodData_Central_foundation_food_csv_2026-04-30"

# Foods we want to investigate
food_ids = [2512380, 2512381, 2644283, 1999630, 746782]

food = pd.read_csv(os.path.join(base, "food.csv"))
food_nutrient = pd.read_csv(
    os.path.join(base, "food_nutrient.csv"),
    low_memory=False
)
nutrient = pd.read_csv(os.path.join(base, "nutrient.csv"))

# Get food names
selected_foods = food[food["fdc_id"].isin(food_ids)]

# Connect nutritional records
data = selected_foods.merge(food_nutrient, on="fdc_id")

data = data.merge(
    nutrient,
    left_on="nutrient_id",
    right_on="id"
)

# Display energy measurements
energy = data[
    data["name"].str.contains("Energy", case=False, na=False)
]

print("\nENERGY RECORDS FOR SELECTED FOODS")
print("=" * 65)

if energy.empty:
    print("No energy records found.")
else:
    print(
        energy[
            ["fdc_id", "description", "name", "amount", "unit_name"]
        ].to_string(index=False)
    )
