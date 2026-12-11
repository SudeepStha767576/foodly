
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.neighbors import NearestNeighbors

# Load prepared meal data
data = pd.read_csv("dataset/knn_meal_data.csv")

print("\nFOODLY - KNN MEAL RECOMMENDATION SYSTEM")
print("=" * 55)

# User preferences (sample test values)
selected_meal_type = "Lunch"
diet_preference = "Vegetarian"
maximum_budget = 120
user_allergies = []

# Apply diet preference
if diet_preference == "Vegan":
    allowed_diets = ["Vegan"]
elif diet_preference == "Vegetarian":
    allowed_diets = ["Vegetarian", "Vegan"]
else:
    allowed_diets = ["Vegetarian", "Vegan", "Non-Vegetarian"]

# Filter meals before KNN
filtered_data = data[
    (data["meal_type"] == selected_meal_type) &
    (data["diet_type"].isin(allowed_diets)) &
    (data["estimated_cost"] <= maximum_budget)
].copy()

if filtered_data.empty:
    print("\nNo meals match the selected preferences.")
    raise SystemExit

# Features used by KNN
numeric_features = [
    "estimated_cost",
    "calories_kcal",
    "protein_g",
    "carbohydrates_g",
    "fat_g"
]

categorical_features = ["diet_type"]

X = filtered_data[numeric_features + categorical_features]

# Scale numerical features and encode diet type
preprocessor = ColumnTransformer(
    transformers=[
        ("numeric", StandardScaler(), numeric_features),
        ("categorical", OneHotEncoder(handle_unknown="ignore"),
         categorical_features)
    ]
)

X_processed = preprocessor.fit_transform(X)

# Train KNN model
number_of_neighbors = min(3, len(filtered_data))

knn_model = NearestNeighbors(
    n_neighbors=number_of_neighbors,
    metric="euclidean"
)

knn_model.fit(X_processed)

# Use the first matching meal as the test example
selected_index = 0
selected_meal = filtered_data.iloc[selected_index]

distances, indices = knn_model.kneighbors(
    X_processed[selected_index:selected_index + 1]
)

print("\nSelected meal:", selected_meal["meal_name"])
print("Meal type:", selected_meal["meal_type"])
print("Diet preference:", diet_preference)
print("Maximum budget: NPR", maximum_budget)

print("\nRecommended meals:\n")

count = 0

for distance, index in zip(distances[0], indices[0]):
    if index == selected_index:
        continue

    meal = filtered_data.iloc[index]
    count += 1

    print(f"{count}. {meal['meal_name']}")
    print("   Cost: NPR", meal["estimated_cost"])
    print("   Calories:", meal["calories_kcal"], "kcal")
    print("   Protein:", meal["protein_g"], "g")
    print("   Similarity distance:", round(distance, 3))
    print()

if count == 0:
    print("No similar meals available.")

print("KNN recommendation test completed!")
