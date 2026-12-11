
import pandas as pd

file_path = "dataset/FoodData_Central_foundation_food_csv_2026-04-30/food.csv"

foods = pd.read_csv(file_path)

print("\nAVAILABLE USDA FOOD TYPES")
print("=" * 45)

print(foods["data_type"].value_counts(dropna=False))

