
import pandas as pd

from database.db_connection import get_db_connection


# Load prepared nutrition data
data = pd.read_csv("dataset/knn_meal_data.csv")

connection = get_db_connection()
cursor = connection.cursor()

try:

    for _, meal in data.iterrows():

        cursor.execute(
            """
            UPDATE meals
            SET calories_kcal = %s,
                protein_g = %s,
                carbohydrates_g = %s,
                fat_g = %s
            WHERE meal_id = %s
            """,
            (
                float(meal["calories_kcal"]),
                float(meal["protein_g"]),
                float(meal["carbohydrates_g"]),
                float(meal["fat_g"]),
                int(meal["meal_id"])
            )
        )

    connection.commit()

    print("Nutrition data transferred successfully!")
    print("Total records processed:", len(data))

except Exception as e:

    connection.rollback()
    print("Error transferring nutrition data:", e)

finally:

    cursor.close()
    connection.close()
