
import pandas as pd
import os

path = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

nutrient = pd.read_csv(os.path.join(path, "nutrient.csv"))
food = pd.read_csv(os.path.join(path, "food.csv"))
food_nutrient = pd.read_csv(
    os.path.join(path, "food_nutrient.csv"),
    low_memory=False
)
foundation = pd.read_csv(os.path.join(path, "foundation_food.csv"))

# Check the energy nutrient names and units
energy = nutrient[
    nutrient["name"].str.contains("Energy", case=False, na=False)
]

print("ENERGY NUTRIENT TYPES:")
print(energy[["id", "name", "unit_name"]].to_string(index=False))

# Connect energy records to food names
data = food[food["fdc_id"].isin(foundation["fdc_id"])]

data = data.merge(food_nutrient, on="fdc_id")
data = data.merge(
    nutrient,
    left_on="nutrient_id",
    right_on="id"
)

data = data[data["name"].str.contains("Energy", case=False, na=False)]

print("\nSAMPLE ENERGY VALUES:")
print(
    data[["description", "name", "amount", "unit_name"]]
    .head(20)
    .to_string(index=False)
)
