
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.neighbors import NearestNeighbors

from database.db_connection import get_db_connection


def recommend_meals(
    meal_type,
    diet_preference,
    maximum_budget,
    number_of_recommendations=3,
    user_allergies=None
):

    # ==========================================
    # 1. LOAD MEALS AND NUTRITION FROM MYSQL
    # ==========================================

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                meal_id,
                meal_name,
                meal_type,
                diet_type,
                ingredients,
                estimated_cost,
                serving_size,
                allergens,
                calories_kcal,
                protein_g,
                carbohydrates_g,
                fat_g
            FROM meals
            ORDER BY meal_id
            """
        )

        meals = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    if not meals:
        print("No meals found in database.")
        return pd.DataFrame()

    data = pd.DataFrame(meals)

    # ==========================================
    # 2. REMOVE MEALS WITHOUT COMPLETE NUTRITION
    # ==========================================

    nutrition_columns = [
        "calories_kcal",
        "protein_g",
        "carbohydrates_g",
        "fat_g"
    ]

    data = data.dropna(subset=nutrition_columns)

    if data.empty:
        print("No meals have complete nutrition information.")
        return pd.DataFrame()

    # ==========================================
    # 3. FILTER BY MEAL TYPE
    # ==========================================

    filtered_data = data[
        data["meal_type"].astype(str).str.strip().str.lower()
        == str(meal_type).strip().lower()
    ].copy()

    print("\n===================================")
    print("MEAL TYPE:", meal_type)
    print("Meals after meal-type filtering:", len(filtered_data))

    # ==========================================
    # 4. FILTER BY DIET PREFERENCE
    # ==========================================

    diet = str(diet_preference or "").strip().lower()

    if diet == "vegetarian":

        filtered_data = filtered_data[
            filtered_data["diet_type"].astype(str).str.lower().isin(
                ["vegetarian", "vegan"]
            )
        ]

    elif diet == "vegan":

        filtered_data = filtered_data[
            filtered_data["diet_type"].astype(str).str.lower()
            == "vegan"
        ]

    print("Meals after diet filtering:", len(filtered_data))

    # ==========================================
    # 5. FILTER BY BUDGET
    # ==========================================

    filtered_data["estimated_cost"] = pd.to_numeric(
        filtered_data["estimated_cost"],
        errors="coerce"
    )

    filtered_data = filtered_data[
        filtered_data["estimated_cost"].notna()
        & (filtered_data["estimated_cost"] >= 0)
        & (filtered_data["estimated_cost"] <= maximum_budget)
    ]

    print("Maximum individual meal budget:", maximum_budget)
    print("Meals after budget filtering:", len(filtered_data))

    # ==========================================
    # 6. FILTER BY ALLERGIES
    # ==========================================

    if user_allergies:

        allergy_list = [
            allergy.strip().lower()
            for allergy in str(user_allergies).split(",")
            if allergy.strip()
        ]

        def contains_allergy(meal):

            ingredients = str(meal.get("ingredients") or "").lower()
            allergens = str(meal.get("allergens") or "").lower()

            meal_text = ingredients + " " + allergens

            return any(
                allergy in meal_text
                for allergy in allergy_list
            )

        filtered_data = filtered_data[
            ~filtered_data.apply(contains_allergy, axis=1)
        ]

    print("Meals after allergy filtering:", len(filtered_data))

    if filtered_data.empty:
        print("No eligible meals for:", meal_type)
        return pd.DataFrame()

    print(
        "Eligible meals:",
        filtered_data[["meal_name", "estimated_cost"]].to_dict("records")
    )

    # ==========================================
    # 7. SELECT KNN FEATURES
    # ==========================================

    numeric_features = [
        "estimated_cost",
        "calories_kcal",
        "protein_g",
        "carbohydrates_g",
        "fat_g"
    ]

    categorical_features = ["diet_type"]

    features = numeric_features + categorical_features

    X = filtered_data[features].copy()

    # ==========================================
    # 8. PREPROCESS THE DATA
    # ==========================================

    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                StandardScaler(),
                numeric_features
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                categorical_features
            )
        ]
    )

    X_processed = preprocessor.fit_transform(X)

    # ==========================================
    # 9. TRAIN KNN MODEL
    # ==========================================

    neighbors = min(
        number_of_recommendations,
        len(filtered_data)
    )

    knn_model = NearestNeighbors(
        n_neighbors=neighbors,
        metric="euclidean"
    )

    knn_model.fit(X_processed)

    # ==========================================
    # 10. GENERATE KNN RECOMMENDATIONS
    # ==========================================

    distances, indices = knn_model.kneighbors(X_processed)

    recommendations = []
    selected_ids = set()

    for row_indices in indices:

        for index in row_indices:

            recommended_meal = filtered_data.iloc[index]

            meal_id = int(recommended_meal["meal_id"])

            if meal_id not in selected_ids:

                recommendations.append(
                    recommended_meal.to_dict()
                )

                selected_ids.add(meal_id)

            if len(recommendations) >= number_of_recommendations:
                return pd.DataFrame(recommendations)

    return pd.DataFrame(recommendations)
