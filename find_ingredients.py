
import pandas as pd

df = pd.read_csv("dataset/food_nutrition_clean.csv")

search_terms = [
    "wheat",
    "flour",
    "rice",
    "gram",
    "chickpea",
    "lemon",
    "citrus",
    "bamboo",
    "shoot",
    "papaya"
]

for term in search_terms:

    print("\n" + "=" * 70)
    print("SEARCH:", term.upper())
    print("=" * 70)

    matches = df[
        df["food_name"].str.contains(
            term,
            case=False,
            na=False
        )
    ]

    if matches.empty:
        print("No matching food found.")

    else:
        print(
            matches[
                [
                    "fdc_id",
                    "food_name",
                    "calories_kcal",
                    "protein_g",
                    "carbohydrates_g"
                ]
            ].to_string(index=False)
        )
