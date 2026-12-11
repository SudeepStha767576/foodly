
import os

folder = os.path.join(
    "dataset",
    "FoodData_Central_foundation_food_csv_2026-04-30"
)

print("\nUSDA DATASET FILES")
print("=" * 60)

for filename in sorted(os.listdir(folder)):
    print(filename)
