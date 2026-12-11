
import pandas as pd

file_path = "dataset/food_nutrition_clean.csv"

df = pd.read_csv(file_path)

nutrients = [
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g",
    "fiber_g",
    "sugar_g",
    "sodium_mg"
]

print("\nFOODLY NUTRITION DATA VALIDATION")
print("=" * 60)

print("\nTotal food records:", len(df))

print("\nMissing values per nutrient:")
print(df[nutrients].isnull().sum())

print("\nComplete records for main nutrients:")

main_nutrients = [
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g"
]

complete = df.dropna(subset=main_nutrients)

print("Complete:", len(complete))
print("Incomplete:", len(df) - len(complete))

print("\nDuplicate food IDs:", df["fdc_id"].duplicated().sum())

print("\nDuplicate food names:", df["food_name"].duplicated().sum())

print("\nSample records:")
print(complete.head(10).to_string(index=False))

print("\nVALIDATION FINISHED")
