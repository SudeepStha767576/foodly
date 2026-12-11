
import pandas as pd
import os

BASE_PATH = "dataset/food_nutrition_clean.csv"

# Original USDA extracted folder
USDA_PATH = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

food = pd.read_csv(os.path.join(USDA_PATH, "food.csv"))

search_terms = [
    "papaya",
    "lemon",
    "bamboo",
    "flattened rice",
    "beaten rice",
    "rice flakes",
    "chickpea flour",
    "gram flour",
    "roasted gram",
    "besan"
]

print("\nSEARCHING ALL USDA FOOD TYPES")
print("=" * 70)

for term in search_terms:
    results = food[
        food["description"].str.contains(
            term, case=False, na=False
        )
    ]

    print(f"\nSEARCH: {term.upper()}")
    print("-" * 70)

    if results.empty:
        print("No matching food found.")
    else:
        print(
            results[
                ["fdc_id", "data_type", "description"]
            ].to_string(index=False)
        )
