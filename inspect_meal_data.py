
import pandas as pd

files = [
    "dataset/meals.csv",
    "dataset/meal_ingredients.csv",
    "dataset/meal_nutrition.csv"
]

for file in files:
    print("\n" + "=" * 65)
    print("FILE:", file)
    print("=" * 65)

    df = pd.read_csv(file)

    print("\nColumns:")
    print(df.columns.tolist())

    print("\nNumber of records:", len(df))

    print("\nFirst 5 records:")
    print(df.head().to_string(index=False))
