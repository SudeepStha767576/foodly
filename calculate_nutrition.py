
import pandas as pd

# Load Foodly datasets
meals = pd.read_csv("dataset/meals.csv")
ingredients = pd.read_csv("dataset/meal_ingredients.csv")
mapping = pd.read_csv("dataset/ingredient_mapping.csv")
nutrition = pd.read_csv("dataset/food_nutrition_clean.csv")

# Nutrition values we want to calculate
nutrient_columns = [
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g"
]

# Clean ingredient names for matching
ingredients["ingredient_name"] = (
    ingredients["ingredient_name"].str.strip().str.lower()
)

mapping["ingredient_name"] = (
    mapping["ingredient_name"].str.strip().str.lower()
)

# Convert USDA IDs into numeric values
mapping["fdc_id"] = pd.to_numeric(
    mapping["fdc_id"],
    errors="coerce"
)

nutrition["fdc_id"] = pd.to_numeric(
    nutrition["fdc_id"],
    errors="coerce"
)

# Connect ingredient names to USDA IDs
ingredient_data = ingredients.merge(
    mapping[["ingredient_name", "fdc_id"]],
    on="ingredient_name",
    how="left"
)

# Connect USDA IDs to nutritional values
ingredient_data = ingredient_data.merge(
    nutrition[["fdc_id"] + nutrient_columns],
    on="fdc_id",
    how="left"
)

# Calculate nutrition for each meal
results = []

for _, meal in meals.iterrows():

    meal_id = meal["meal_id"]

    meal_items = ingredient_data[
        ingredient_data["meal_id"] == meal_id
    ]

    missing_ingredients = []

    # Check whether every ingredient has complete nutrition data
    for _, item in meal_items.iterrows():

        if (
            pd.isna(item["fdc_id"])
            or any(
                pd.isna(item[column])
                for column in nutrient_columns
            )
        ):
            missing_ingredients.append(
                item["ingredient_name"]
            )

    # Remove duplicate missing ingredient names
    missing_ingredients = sorted(
        set(missing_ingredients)
    )

    # Calculate totals only when every ingredient is available
    if not missing_ingredients and len(meal_items) > 0:

        totals = {}

        for nutrient in nutrient_columns:

            totals[nutrient] = round(
                (
                    meal_items["quantity_g"]
                    * meal_items[nutrient]
                    / 100
                ).sum(),
                2
            )

        status = "Complete"

    else:

        totals = {
            nutrient: None
            for nutrient in nutrient_columns
        }

        status = "Incomplete"

    results.append({
        "meal_id": meal_id,
        "meal_name": meal["meal_name"],
        "calories_kcal": totals["calories_kcal"],
        "protein_g": totals["protein_g"],
        "carbohydrates_g": totals["carbohydrates_g"],
        "fat_g": totals["fat_g"],
        "status": status,
        "missing_ingredients": ", ".join(
            missing_ingredients
        )
    })

# Create final nutrition table
meal_nutrition = pd.DataFrame(results)

# Save results
meal_nutrition.to_csv(
    "dataset/meal_nutrition.csv",
    index=False
)

# Display results
print("\nFOODLY NUTRITION CALCULATOR")
print("=" * 60)

print("\nMeal nutrition results:")
print(meal_nutrition.to_string(index=False))

print("\nStatus summary:")
print(meal_nutrition["status"].value_counts())

print("\nSaved successfully:")
print("dataset/meal_nutrition.csv")
