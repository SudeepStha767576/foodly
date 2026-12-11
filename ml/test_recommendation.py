
from recommendation_engine import recommend_meals

recommendations = recommend_meals(
    meal_type="Lunch",
    diet_preference="Vegetarian",
    maximum_budget=120,
    number_of_recommendations=3
)

print("\nFOODLY MEAL RECOMMENDATIONS")
print("=" * 50)

if recommendations.empty:
    print("No suitable meals found.")

else:
    print(recommendations[
        [
            "meal_name",
            "meal_type",
            "diet_type",
            "estimated_cost",
            "calories_kcal",
            "protein_g"
        ]
    ].to_string(index=False))
