
import pandas as pd
import os

# File locations
MEALS_FILE = "dataset/meals.csv"
NUTRITION_FILE = "dataset/meal_nutrition.csv"

OUTPUT_FILE = "dataset/knn_meal_data.csv"

print("\nFOODLY - KNN DATA PREPARATION")
print("=" * 60)

# Load meal and nutrition datasets
meals = pd.read_csv(MEALS_FILE)
nutrition = pd.read_csv(NUTRITION_FILE)

# Join both datasets using meal_id
data = pd.merge(
    meals,
    nutrition,
    on=["meal_id", "meal_name"],
    how="inner"
)

# Keep only meals with complete nutrition
data = data[data["status"] == "Complete"].copy()

# Required nutritional features
nutrition_columns = [
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g"
]

# Remove records with missing nutritional values
data = data.dropna(subset=nutrition_columns)

# Convert meal types into numerical features
data["meal_type_code"] = data["meal_type"].map({
    "Breakfast": 1,
    "Lunch": 2,
    "Dinner": 3,
    "Snack": 4
})

# Convert dietary types into numerical features
data["diet_type_code"] = data["diet_type"].map({
    "Vegetarian": 1,
    "Non-Vegetarian": 2,
    "Vegan": 3
})

# Select features for the first KNN prototype
knn_data = data[
    [
        "meal_id",
        "meal_name",
        "meal_type",
        "diet_type",
        "estimated_cost",
        "calories_kcal",
        "protein_g",
        "carbohydrates_g",
        "fat_g",
        "meal_type_code",
        "diet_type_code"
    ]
].copy()

# Save prepared dataset
knn_data.to_csv(OUTPUT_FILE, index=False)

print("\nTotal available meals:", len(meals))
print("Meals with complete nutrition:", len(knn_data))

print("\nPrepared KNN dataset:")
print(knn_data.to_string(index=False))

print("\nSaved successfully:", OUTPUT_FILE)
