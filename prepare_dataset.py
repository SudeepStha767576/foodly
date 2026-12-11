
import pandas as pd
import os

# USDA dataset folder
dataset_path = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

# Load USDA CSV files
food = pd.read_csv(
    os.path.join(dataset_path, "food.csv")
)

food_nutrient = pd.read_csv(
    os.path.join(dataset_path, "food_nutrient.csv"),
    low_memory=False
)

nutrient = pd.read_csv(
    os.path.join(dataset_path, "nutrient.csv")
)

foundation = pd.read_csv(
    os.path.join(dataset_path, "foundation_food.csv")
)

# Keep only Foundation Foods
food = food[
    food["fdc_id"].isin(foundation["fdc_id"])
]

# Connect food names with nutritional information
data = food.merge(
    food_nutrient,
    on="fdc_id"
)

data = data.merge(
    nutrient,
    left_on="nutrient_id",
    right_on="id"
)

# Select required nutrients
selected_nutrients = {
    "Protein": 1003,
    "Carbohydrate, by difference": 1005,
    "Total lipid (fat)": 1004,
    "Fiber, total dietary": 1079,
    "Sugars, Total": 1063,
    "Sodium, Na": 1093
}

# Filter non-energy nutrients
other_data = data[
    data["nutrient_id"].isin(selected_nutrients.values())
].copy()

# Select energy records separately
energy_data = data[
    data["nutrient_id"].isin([1008, 2047, 2048])
].copy()

# Prioritize energy records:
# 1008 = Energy
# 2047 = Energy (Atwater General Factors)
# 2048 = Energy (Atwater Specific Factors)
energy_data["energy_priority"] = energy_data["nutrient_id"].map({
    1008: 1,
    2047: 2,
    2048: 3
})

# Keep one preferred energy value per food
energy_data = energy_data.sort_values(
    "energy_priority"
)

energy_data = energy_data.drop_duplicates(
    subset=["fdc_id"],
    keep="first"
)

energy_data = energy_data[
    ["fdc_id", "amount"]
].rename(columns={
    "amount": "calories_kcal"
})

# Convert other nutrients into separate columns
clean_data = other_data.pivot_table(
    index=["fdc_id", "description"],
    columns="name",
    values="amount",
    aggfunc="first"
).reset_index()

# Add the selected calorie values
clean_data = clean_data.merge(
    energy_data,
    on="fdc_id",
    how="left"
)

# Rename columns for Foodly
clean_data = clean_data.rename(columns={
    "description": "food_name",
    "Protein": "protein_g",
    "Carbohydrate, by difference": "carbohydrates_g",
    "Total lipid (fat)": "fat_g",
    "Fiber, total dietary": "fiber_g",
    "Sugars, Total": "sugar_g",
    "Sodium, Na": "sodium_mg"
})

# Ensure all expected columns exist
expected_columns = [
    "fdc_id",
    "food_name",
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g",
    "fiber_g",
    "sugar_g",
    "sodium_mg"
]

for column in expected_columns:
    if column not in clean_data.columns:
        clean_data[column] = pd.NA

clean_data = clean_data[expected_columns]

# Save cleaned dataset
output_path = os.path.join(
    "dataset",
    "food_nutrition_clean.csv"
)

clean_data.to_csv(
    output_path,
    index=False
)

# Display results
print("\nFoodly nutrition dataset updated successfully!")
print("Total foods:", len(clean_data))

print("\nColumns:")
print(clean_data.columns.tolist())

print("\nFirst 10 foods:")
print(clean_data.head(10).to_string(index=False))

print("\nEnergy check for selected foods:")
print(
    clean_data[
        clean_data["food_name"].str.contains(
            "rice|lentils|milk",
            case=False,
            na=False
        )
    ][
        ["fdc_id", "food_name", "calories_kcal"]
    ].to_string(index=False)
)

print("\nSaved to:", output_path)
