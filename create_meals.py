
import pandas as pd
import os

# Foodly meal database
meals = [
    {
        "meal_id": 1,
        "meal_name": "Dal Bhat Tarkari",
        "meal_type": "Lunch",
        "diet_type": "Vegetarian",
        "ingredients": "Rice, lentils, spinach, potato",
        "estimated_cost": 100,
        "serving_size": "1 plate",
        "allergens": "None specified"
    },
    {
        "meal_id": 2,
        "meal_name": "Vegetable Khichdi",
        "meal_type": "Lunch",
        "diet_type": "Vegetarian",
        "ingredients": "Rice, lentils, carrot, peas",
        "estimated_cost": 70,
        "serving_size": "1 bowl",
        "allergens": "None specified"
    },
    {
        "meal_id": 3,
        "meal_name": "Roti Tarkari",
        "meal_type": "Breakfast",
        "diet_type": "Vegetarian",
        "ingredients": "Wheat flour, potato, onion, tomato",
        "estimated_cost": 60,
        "serving_size": "2 rotis with curry",
        "allergens": "Gluten"
    },
    {
        "meal_id": 4,
        "meal_name": "Boiled Eggs and Banana",
        "meal_type": "Breakfast",
        "diet_type": "Non-Vegetarian",
        "ingredients": "Egg, banana",
        "estimated_cost": 45,
        "serving_size": "2 eggs and 1 banana",
        "allergens": "Egg"
    },
    {
        "meal_id": 5,
        "meal_name": "Chiura and Boiled Eggs",
        "meal_type": "Breakfast",
        "diet_type": "Non-Vegetarian",
        "ingredients": "Beaten rice, eggs",
        "estimated_cost": 55,
        "serving_size": "1 plate",
        "allergens": "Egg"
    },
    {
        "meal_id": 6,
        "meal_name": "Vegetable Fried Rice",
        "meal_type": "Lunch",
        "diet_type": "Vegetarian",
        "ingredients": "Rice, carrot, cabbage, onion",
        "estimated_cost": 75,
        "serving_size": "1 plate",
        "allergens": "None specified"
    },
    {
        "meal_id": 7,
        "meal_name": "Oats with Milk and Banana",
        "meal_type": "Breakfast",
        "diet_type": "Vegetarian",
        "ingredients": "Oats, milk, banana",
        "estimated_cost": 65,
        "serving_size": "1 bowl",
        "allergens": "Milk, oats"
    },
    {
        "meal_id": 8,
        "meal_name": "Boiled Chickpeas",
        "meal_type": "Snack",
        "diet_type": "Vegan",
        "ingredients": "Chickpeas, onion, lemon",
        "estimated_cost": 35,
        "serving_size": "1 bowl",
        "allergens": "Legumes"
    },
    {
        "meal_id": 9,
        "meal_name": "Vegetable Soup",
        "meal_type": "Dinner",
        "diet_type": "Vegan",
        "ingredients": "Carrot, cabbage, tomato, onion",
        "estimated_cost": 50,
        "serving_size": "1 bowl",
        "allergens": "None specified"
    },
    {
        "meal_id": 10,
        "meal_name": "Chicken Rice",
        "meal_type": "Lunch",
        "diet_type": "Non-Vegetarian",
        "ingredients": "Rice, chicken, onion, tomato",
        "estimated_cost": 130,
        "serving_size": "1 plate",
        "allergens": "None specified"
    },
    {
        "meal_id": 11,
        "meal_name": "Satu Drink",
        "meal_type": "Snack",
        "diet_type": "Vegan",
        "ingredients": "Roasted gram flour, water",
        "estimated_cost": 25,
        "serving_size": "1 glass",
        "allergens": "Legumes"
    },
    {
        "meal_id": 12,
        "meal_name": "Egg Omelette and Roti",
        "meal_type": "Breakfast",
        "diet_type": "Non-Vegetarian",
        "ingredients": "Egg, wheat flour, onion",
        "estimated_cost": 65,
        "serving_size": "1 serving",
        "allergens": "Egg, gluten"
    },
    {
        "meal_id": 13,
        "meal_name": "Aloo Tama",
        "meal_type": "Dinner",
        "diet_type": "Vegan",
        "ingredients": "Potato, bamboo shoots, tomato",
        "estimated_cost": 55,
        "serving_size": "1 bowl",
        "allergens": "None specified"
    },
    {
        "meal_id": 14,
        "meal_name": "Fruit Bowl",
        "meal_type": "Snack",
        "diet_type": "Vegan",
        "ingredients": "Apple, banana, papaya",
        "estimated_cost": 50,
        "serving_size": "1 bowl",
        "allergens": "None specified"
    },
    {
        "meal_id": 15,
        "meal_name": "Milk and Boiled Egg",
        "meal_type": "Snack",
        "diet_type": "Non-Vegetarian",
        "ingredients": "Milk, egg",
        "estimated_cost": 40,
        "serving_size": "1 glass milk and 1 egg",
        "allergens": "Milk, egg"
    }
]

# Convert records into a DataFrame
df = pd.DataFrame(meals)

# Save inside the dataset folder
output_path = os.path.join("dataset", "meals.csv")

df.to_csv(output_path, index=False)

print("\nFoodly meal database created successfully!")
print("Total meals:", len(df))
print("\nMeal database columns:")
print(df.columns.tolist())

print("\nAvailable meals:")
print(df[["meal_id", "meal_name", "meal_type", "diet_type", "estimated_cost"]].to_string(index=False))

print("\nSaved to:", output_path)
