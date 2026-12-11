
import os
import pandas as pd

dataset_path = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

# Load the required USDA files
foods = pd.read_csv(
    os.path.join(dataset_path, "food.csv"),
    low_memory=False
)

foundation = pd.read_csv(
    os.path.join(dataset_path, "foundation_food.csv"),
    low_memory=False
)

food_nutrients = pd.read_csv(
    os.path.join(dataset_path, "food_nutrient.csv"),
    low_memory=False
)

nutrients = pd.read_csv(
    os.path.join(dataset_path, "nutrient.csv"),
    low_memory=False
)

# Keep only Foundation Foods
foundation_foods = foundation.merge(
    foods,
    on="fdc_id",
    how="left"
)

# Connect nutritional values with their nutrient names
nutrition_data = food_nutrients.merge(
    nutrients,
    left_on="nutrient_id",
    right_on="id",
    how="left"
)

# Connect nutrition data with food names
final_data = foundation_foods.merge(
    nutrition_data,
    on="fdc_id",
    how="inner"
)

print("\nTOTAL FOUNDATION FOODS:", len(foundation_foods))
print("TOTAL CONNECTED NUTRITION RECORDS:", len(final_data))

print("\nFIRST 20 FOUNDATION FOOD NAMES:")
print(foundation_foods["description"].head(20).to_string(index=False))

print("\nAVAILABLE NUTRIENTS:")
print(sorted(final_data["name"].dropna().unique()))

print("\nSAMPLE CONNECTED NUTRITION DATA:")
print(
    final_data[
        ["description", "name", "amount", "unit_name"]
    ].head(20).to_string(index=False)
)
