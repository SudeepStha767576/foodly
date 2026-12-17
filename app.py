
import os
import re
import math

from itertools import product

from itsdangerous import (
    URLSafeTimedSerializer,
    SignatureExpired,
    BadSignature
)

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, flash
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.db_connection import get_db_connection
from ml.recommendation_engine import recommend_meals


# ==========================================
# FLASK CONFIGURATION
# ==========================================

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY")

if not app.secret_key:
    raise RuntimeError(
        "Set the SECRET_KEY environment variable before starting the app."
    )


# ==========================================
# PASSWORD RESET HELPER FUNCTIONS
# ==========================================

def generate_reset_token(email):

    serializer = URLSafeTimedSerializer(app.secret_key)

    return serializer.dumps(
        email,
        salt="foodly-password-reset"
    )


def verify_reset_token(token):

    serializer = URLSafeTimedSerializer(app.secret_key)

    try:
        return serializer.loads(
            token,
            salt="foodly-password-reset",
            max_age=1800
        )

    except (SignatureExpired, BadSignature):
        return None


# ==========================================
# MEAL PLAN HELPER FUNCTIONS
# ==========================================

def get_meal_cost(meal):

    try:
        cost = float(meal.get("estimated_cost") or 0)

        if not math.isfinite(cost) or cost < 0:
            return 0.0

        return cost

    except (ValueError, TypeError):
        return 0.0


def choose_meal_combination(candidates_by_type, meal_types, budget):

    """
    Find the best KNN-ranked combination that fits the total budget.

    If no combination fits, return the cheapest available combination.
    """

    candidate_lists = []

    for meal_type in meal_types:

        options = candidates_by_type.get(meal_type, [])

        if not options:
            return None, False

        candidate_lists.append(options)

    best_plan = None
    best_rank_score = None
    best_cost = None

    cheapest_plan = None
    cheapest_cost = float("inf")
    cheapest_rank_score = float("inf")

    # Try every possible combination of the KNN candidates.
    for combination in product(*candidate_lists):

        combination = list(combination)

        total_cost = sum(
            get_meal_cost(meal)
            for meal in combination
        )

        # Calculate the position of each meal in its KNN result list.
        rank_score = 0

        for meal_type, selected_meal in zip(
            meal_types,
            combination
        ):

            options = candidates_by_type[meal_type]

            for rank, option in enumerate(options):

                if str(option.get("meal_id")) == str(
                    selected_meal.get("meal_id")
                ):

                    rank_score += rank
                    break

        # Track the cheapest available combination.
        if (
            total_cost < cheapest_cost
            or (
                math.isclose(total_cost, cheapest_cost)
                and rank_score < cheapest_rank_score
            )
        ):

            cheapest_plan = combination
            cheapest_cost = total_cost
            cheapest_rank_score = rank_score

        # Track the best-ranked combination within budget.
        if total_cost <= budget:

            if (
                best_plan is None
                or rank_score < best_rank_score
                or (
                    rank_score == best_rank_score
                    and total_cost < best_cost
                )
            ):

                best_plan = combination
                best_rank_score = rank_score
                best_cost = total_cost

    if best_plan is not None:

        return best_plan, False

    # No combination fits the budget.
    # Return the cheapest combination and report the over-budget status.
    if cheapest_plan is not None:

        return cheapest_plan, True

    return None, False


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# PUBLIC INTERACTIVE MEAL PLANNER DEMO
# ==========================================

@app.route("/demo", methods=["POST"])
def demo():

    diet_type = request.form.get(
        "diet_type", "Vegetarian"
    ).strip()

    meal_routine = request.form.get(
        "meal_routine", "3 Meals"
    ).strip()

    try:

        daily_budget = float(
            request.form.get("budget", 250)
        )

        if not math.isfinite(daily_budget) or daily_budget <= 0:
            raise ValueError

    except (ValueError, TypeError):

        return render_template(
            "index.html",
            demo_error="Please enter a valid budget greater than zero."
        )

    if diet_type not in [
        "Vegetarian",
        "Non-Vegetarian"
    ]:

        return render_template(
            "index.html",
            demo_error="Please select a valid diet preference."
        )

    # Determine required meal categories.
    if meal_routine.lower() == "2 meals":

        required_meal_types = [
            "Breakfast",
            "Lunch"
        ]

        include_snack = False

    elif meal_routine.lower() == "3 meals":

        required_meal_types = [
            "Breakfast",
            "Lunch",
            "Dinner"
        ]

        include_snack = False

    elif meal_routine.lower() == "3 meals + snacks":

        required_meal_types = [
            "Breakfast",
            "Lunch",
            "Dinner"
        ]

        include_snack = True

    else:

        return render_template(
            "index.html",
            demo_error="Please select a valid meal routine."
        )

    try:

        # ==========================================
        # 1. GET KNN RECOMMENDATIONS
        # ==========================================

        candidates_by_type = {}

        all_recommendations = []

        meal_types_to_search = list(required_meal_types)

        if include_snack:
            meal_types_to_search.append("Snack")

        for meal_type in meal_types_to_search:

            results = recommend_meals(
                meal_type=meal_type,
                diet_preference=diet_type,
                maximum_budget=daily_budget,
                number_of_recommendations=10,
                user_allergies=None
            )

            if results is not None and not results.empty:

                meal_records = results.to_dict(
                    orient="records"
                )

                # Remove invalid or individually unaffordable meals.
                valid_records = []

                for meal in meal_records:

                    cost = get_meal_cost(meal)

                    if cost <= daily_budget:

                        valid_records.append(meal)

                candidates_by_type[meal_type] = valid_records

                all_recommendations.extend(valid_records)

            else:

                candidates_by_type[meal_type] = []

        # ==========================================
        # 2. CHECK REQUIRED MEAL CATEGORIES
        # ==========================================

        missing_categories = [
            meal_type
            for meal_type in required_meal_types
            if not candidates_by_type.get(meal_type)
        ]

        if missing_categories:

            return render_template(
                "index.html",
                demo_error=(
                    "Foodly could not find suitable meals for: "
                    + ", ".join(missing_categories)
                    + ". Please try another budget or diet preference."
                )
            )

        # ==========================================
        # 3. FIND THE BEST COMBINATION WITHIN BUDGET
        # ==========================================

        meal_plan, no_budget_combination = choose_meal_combination(
            candidates_by_type,
            required_meal_types,
            daily_budget
        )

        if not meal_plan:

            return render_template(
                "index.html",
                demo_error=(
                    "No suitable meal combination was found. "
                    "Please try a different budget."
                )
            )

        # ==========================================
        # 4. ADD SNACK ONLY IF IT FITS
        # ==========================================

        if include_snack:

            main_meal_cost = sum(
                get_meal_cost(meal)
                for meal in meal_plan
            )

            remaining_budget = daily_budget - main_meal_cost

            snack_options = candidates_by_type.get(
                "Snack", []
            )

            # Choose the highest-ranked snack that fits.
            for snack in snack_options:

                snack_cost = get_meal_cost(snack)

                if snack_cost <= remaining_budget:

                    meal_plan.append(snack)

                    break

        # ==========================================
        # 5. CALCULATE ACTUAL TOTAL COST
        # ==========================================

        demo_total = sum(
            get_meal_cost(meal)
            for meal in meal_plan
        )

        # Always calculate the final budget status from the actual total.
        demo_budget_exceeded = (
            demo_total > daily_budget
        )

        # ==========================================
        # 6. CALCULATE TOTAL NUTRITION
        # ==========================================

        demo_calories = sum(
            float(meal.get("calories_kcal") or 0)
            for meal in meal_plan
        )

        demo_protein = sum(
            float(meal.get("protein_g") or 0)
            for meal in meal_plan
        )

        demo_carbs = sum(
            float(meal.get("carbohydrates_g") or 0)
            for meal in meal_plan
        )

        demo_fat = sum(
            float(meal.get("fat_g") or 0)
            for meal in meal_plan
        )

        # ==========================================
        # 7. DISPLAY DEMO RESULTS
        # ==========================================

        return render_template(
            "index.html",
            demo_plan=meal_plan,
            demo_total=demo_total,
            demo_budget=daily_budget,
            demo_budget_exceeded=demo_budget_exceeded,
            demo_calories=demo_calories,
            demo_protein=demo_protein,
            demo_carbs=demo_carbs,
            demo_fat=demo_fat
        )

    except Exception:

        app.logger.exception(
            "Public meal planner demo failed."
        )

        return render_template(
            "index.html",
            demo_error=(
                "The meal planner demo could not be generated. "
                "Please try again."
            )
        )


# ==========================================
# USER REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get(
            "username", ""
        ).strip()

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        gmail_pattern = r"^[a-zA-Z0-9._%+-]+@gmail\.com$"

        password_pattern = (
            r"^(?=.*[A-Za-z])(?=.*[0-9])"
            r"(?=.*[^A-Za-z0-9]).{8,}$"
        )

        if not re.match(gmail_pattern, email):

            return render_template(
                "register.html",
                error=(
                    "Please enter a valid Gmail address "
                    "ending in @gmail.com."
                )
            )

        if not re.match(password_pattern, password):

            return render_template(
                "register.html",
                error=(
                    "Password must be at least 8 characters long "
                    "and include at least one letter, one number, "
                    "and one special character."
                )
            )

        password_hash = generate_password_hash(password)

        connection = get_db_connection()
        cursor = connection.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO users (
                    username,
                    email,
                    password_hash
                )
                VALUES (%s, %s, %s)
                """,
                (username, email, password_hash)
            )

            connection.commit()

            flash(
                "Registration successful! Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        except Exception as e:

            connection.rollback()

            if getattr(e, "errno", None) == 1062:

                return render_template(
                    "register.html",
                    error="Username or email already exists."
                )

            return render_template(
                "register.html",
                error="Registration failed. Please try again."
            )

        finally:

            cursor.close()
            connection.close()

    return render_template("register.html")


# ==========================================
# USER LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip()

        password = request.form.get(
            "password", ""
        )

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:

            cursor.execute(
                "SELECT * FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            if user and check_password_hash(
                user["password_hash"],
                password
            ):

                session["user_id"] = user["user_id"]
                session["username"] = user["username"]
                session["role"] = user["role"]

                if user["role"] == "admin":

                    return redirect(
                        url_for("admin_dashboard")
                    )

                return redirect(
                    url_for("profile")
                )

            return render_template(
                "login.html",
                error="Invalid email or password."
            )

        finally:

            cursor.close()
            connection.close()

    return render_template("login.html")


# ==========================================
# FORGOT PASSWORD
# ==========================================

@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    reset_link = None

    if request.method == "POST":

        email = request.form.get(
            "email", ""
        ).strip().lower()

        connection = None
        cursor = None

        try:

            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                """
                SELECT email
                FROM users
                WHERE LOWER(email) = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

            if user:

                token = generate_reset_token(
                    user["email"]
                )

                reset_link = url_for(
                    "reset_password",
                    token=token,
                    _external=True
                )

                flash(
                    "Demo reset link generated successfully!",
                    "success"
                )

            else:

                flash(
                    "No account was found with this email address.",
                    "error"
                )

        except Exception:

            app.logger.exception(
                "Demo password reset error."
            )

            flash(
                "Something went wrong. Please try again.",
                "error"
            )

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None:
                connection.close()

    return render_template(
        "forgot_password.html",
        reset_link=reset_link
    )


# ==========================================
# RESET PASSWORD
# ==========================================

@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    email = verify_reset_token(token)

    if not email:

        flash(
            "Your password reset link is invalid or has expired.",
            "error"
        )

        return redirect(
            url_for("forgot_password")
        )

    if request.method == "POST":

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        password_pattern = (
            r"^(?=.*[A-Za-z])(?=.*[0-9])"
            r"(?=.*[^A-Za-z0-9]).{8,}$"
        )

        if not re.match(password_pattern, password):

            flash(
                "Password must be at least 8 characters and include "
                "a letter, a number and a special character.",
                "error"
            )

            return render_template(
                "reset_password.html"
            )

        if password != confirm_password:

            flash(
                "The passwords do not match.",
                "error"
            )

            return render_template(
                "reset_password.html"
            )

        connection = None
        cursor = None

        try:

            connection = get_db_connection()
            cursor = connection.cursor()

            password_hash = generate_password_hash(
                password
            )

            cursor.execute(
                """
                UPDATE users
                SET password_hash = %s
                WHERE email = %s
                """,
                (password_hash, email)
            )

            if cursor.rowcount == 0:

                connection.rollback()

                flash(
                    "Could not update your password. Please try again.",
                    "error"
                )

                return render_template(
                    "reset_password.html"
                )

            connection.commit()

            flash(
                "Your password has been changed successfully. "
                "Please log in.",
                "success"
            )

            return redirect(
                url_for("login")
            )

        except Exception:

            if connection is not None:
                connection.rollback()

            app.logger.exception(
                "Password update failed."
            )

            flash(
                "Could not update your password. Please try again.",
                "error"
            )

            return render_template(
                "reset_password.html"
            )

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None:
                connection.close()

    return render_template("reset_password.html")


# ==========================================
# USER PROFILE
# ==========================================

@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        age = request.form.get("age") or None
        gender = request.form.get("gender") or None
        height_cm = request.form.get("height_cm") or None
        weight_kg = request.form.get("weight_kg") or None
        health_goal = request.form.get("health_goal") or None
        diet_type = request.form.get("diet_type") or None
        preferred_foods = request.form.get("preferred_foods") or None
        disliked_foods = request.form.get("disliked_foods") or None
        allergies = request.form.get("allergies") or None
        budget_type = request.form.get("budget_type") or None
        budget_amount = request.form.get("budget_amount") or None
        activity_level = request.form.get("activity_level") or None
        meal_routine = request.form.get("meal_routine") or None

        try:

            cursor.execute(
                """
                SELECT profile_id
                FROM user_profiles
                WHERE user_id = %s
                """,
                (session["user_id"],)
            )

            existing_profile = cursor.fetchone()

            if existing_profile:

                cursor.execute(
                    """
                    UPDATE user_profiles
                    SET age=%s,
                        gender=%s,
                        height_cm=%s,
                        weight_kg=%s,
                        health_goal=%s,
                        diet_type=%s,
                        preferred_foods=%s,
                        disliked_foods=%s,
                        allergies=%s,
                        budget_type=%s,
                        budget_amount=%s,
                        activity_level=%s,
                        meal_routine=%s
                    WHERE user_id=%s
                    """,
                    (
                        age,
                        gender,
                        height_cm,
                        weight_kg,
                        health_goal,
                        diet_type,
                        preferred_foods,
                        disliked_foods,
                        allergies,
                        budget_type,
                        budget_amount,
                        activity_level,
                        meal_routine,
                        session["user_id"]
                    )
                )

            else:

                cursor.execute(
                    """
                    INSERT INTO user_profiles (
                        user_id,
                        age,
                        gender,
                        height_cm,
                        weight_kg,
                        health_goal,
                        diet_type,
                        preferred_foods,
                        disliked_foods,
                        allergies,
                        budget_type,
                        budget_amount,
                        activity_level,
                        meal_routine
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, %s
                    )
                    """,
                    (
                        session["user_id"],
                        age,
                        gender,
                        height_cm,
                        weight_kg,
                        health_goal,
                        diet_type,
                        preferred_foods,
                        disliked_foods,
                        allergies,
                        budget_type,
                        budget_amount,
                        activity_level,
                        meal_routine
                    )
                )

            connection.commit()

            flash(
                "Profile saved successfully! Here are your meal recommendations.",
                "success"
            )

            return redirect(
                url_for("recommendations")
            )

        except Exception as e:

            connection.rollback()

            flash(
                "Could not save profile: " + str(e),
                "error"
            )

    cursor.execute(
        """
        SELECT *
        FROM user_profiles
        WHERE user_id = %s
        """,
        (session["user_id"],)
    )

    user_profile = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        "profile.html",
        profile=user_profile
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@app.route("/admin")
def admin_dashboard():

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash(
            "Admin access required.",
            "error"
        )

        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM meals ORDER BY meal_id"
    )

    meals = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "admin.html",
        meals=meals
    )


# ==========================================
# ADD NEW MEAL
# ==========================================

@app.route("/admin/meals/add", methods=["POST"])
def add_meal():

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash("Access denied.", "error")

        return redirect(url_for("login"))

    meal_name = request.form.get(
        "meal_name", ""
    ).strip()

    meal_type = request.form.get(
        "meal_type", ""
    ).strip()

    diet_type = request.form.get(
        "diet_type", ""
    ).strip()

    ingredients = request.form.get(
        "ingredients", ""
    ).strip()

    serving_size = request.form.get(
        "serving_size", ""
    ).strip()

    allergens = request.form.get(
        "allergens", ""
    ).strip()

    try:

        estimated_cost = float(
            request.form.get("estimated_cost", "")
        )

        calories_kcal = float(
            request.form.get("calories_kcal", "")
        )

        protein_g = float(
            request.form.get("protein_g", "")
        )

        carbohydrates_g = float(
            request.form.get("carbohydrates_g", "")
        )

        fat_g = float(
            request.form.get("fat_g", "")
        )

        values = [
            estimated_cost,
            calories_kcal,
            protein_g,
            carbohydrates_g,
            fat_g
        ]

        if any(
            value < 0 or not math.isfinite(value)
            for value in values
        ):
            raise ValueError

    except (ValueError, TypeError):

        flash(
            "Please enter valid non-negative cost and nutrition values.",
            "error"
        )

        return redirect(
            url_for("admin_dashboard")
        )

    if not all([
        meal_name,
        meal_type,
        diet_type,
        ingredients,
        serving_size
    ]):

        flash(
            "Please complete all required meal fields.",
            "error"
        )

        return redirect(
            url_for("admin_dashboard")
        )

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            INSERT INTO meals (
                meal_name,
                meal_type,
                diet_type,
                ingredients,
                estimated_cost,
                calories_kcal,
                protein_g,
                carbohydrates_g,
                fat_g,
                serving_size,
                allergens
            )
            VALUES (
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s
            )
            """,
            (
                meal_name,
                meal_type,
                diet_type,
                ingredients,
                estimated_cost,
                calories_kcal,
                protein_g,
                carbohydrates_g,
                fat_g,
                serving_size,
                allergens
            )
        )

        connection.commit()

        flash(
            "Meal added successfully!",
            "success"
        )

    except Exception as e:

        connection.rollback()

        flash(
            "Could not add meal: " + str(e),
            "error"
        )

    finally:

        cursor.close()
        connection.close()

    return redirect(
        url_for("admin_dashboard")
    )


# ==========================================
# EDIT EXISTING MEAL
# ==========================================

@app.route(
    "/admin/meals/edit/<int:meal_id>",
    methods=["GET", "POST"]
)
def edit_meal(meal_id):

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash("Access denied.", "error")

        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        meal_name = request.form.get(
            "meal_name", ""
        ).strip()

        meal_type = request.form.get(
            "meal_type", ""
        ).strip()

        diet_type = request.form.get(
            "diet_type", ""
        ).strip()

        ingredients = request.form.get(
            "ingredients", ""
        ).strip()

        serving_size = request.form.get(
            "serving_size", ""
        ).strip()

        allergens = request.form.get(
            "allergens", ""
        ).strip()

        try:

            estimated_cost = float(
                request.form.get("estimated_cost", "")
            )

            calories_kcal = float(
                request.form.get("calories_kcal", "")
            )

            protein_g = float(
                request.form.get("protein_g", "")
            )

            carbohydrates_g = float(
                request.form.get("carbohydrates_g", "")
            )

            fat_g = float(
                request.form.get("fat_g", "")
            )

            values = [
                estimated_cost,
                calories_kcal,
                protein_g,
                carbohydrates_g,
                fat_g
            ]

            if any(
                value < 0 or not math.isfinite(value)
                for value in values
            ):
                raise ValueError

        except (ValueError, TypeError):

            connection.rollback()
            cursor.close()
            connection.close()

            flash(
                "Please enter valid non-negative cost and nutrition values.",
                "error"
            )

            return redirect(
                url_for("edit_meal", meal_id=meal_id)
            )

        if not all([
            meal_name,
            meal_type,
            diet_type,
            ingredients,
            serving_size
        ]):

            cursor.close()
            connection.close()

            flash(
                "Please complete all required meal fields.",
                "error"
            )

            return redirect(
                url_for("edit_meal", meal_id=meal_id)
            )

        try:

            cursor.execute(
                """
                UPDATE meals
                SET meal_name=%s,
                    meal_type=%s,
                    diet_type=%s,
                    ingredients=%s,
                    estimated_cost=%s,
                    serving_size=%s,
                    allergens=%s,
                    calories_kcal=%s,
                    protein_g=%s,
                    carbohydrates_g=%s,
                    fat_g=%s
                WHERE meal_id=%s
                """,
                (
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
                    fat_g,
                    meal_id
                )
            )

            if cursor.rowcount == 0:

                connection.rollback()

                flash(
                    "No changes were made, or meal was not found.",
                    "error"
                )

            else:

                connection.commit()

                flash(
                    "Meal updated successfully!",
                    "success"
                )

            return redirect(
                url_for("admin_dashboard")
            )

        except Exception as e:

            connection.rollback()

            flash(
                "Could not update meal: " + str(e),
                "error"
            )

            return redirect(
                url_for("admin_dashboard")
            )

        finally:

            cursor.close()
            connection.close()

    try:

        cursor.execute(
            "SELECT * FROM meals WHERE meal_id = %s",
            (meal_id,)
        )

        meal = cursor.fetchone()

        if not meal:

            flash(
                "Meal not found.",
                "error"
            )

            return redirect(
                url_for("admin_dashboard")
            )

        return render_template(
            "edit_meal.html",
            meal=meal
        )

    except Exception as e:

        flash(
            "Could not load meal: " + str(e),
            "error"
        )

        return redirect(
            url_for("admin_dashboard")
        )

    finally:

        cursor.close()
        connection.close()


# ==========================================
# DELETE MEAL
# ==========================================

@app.route(
    "/admin/meals/delete/<int:meal_id>",
    methods=["POST"]
)
def delete_meal(meal_id):

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash(
            "Access denied. Admin login required.",
            "error"
        )

        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            "DELETE FROM meals WHERE meal_id = %s",
            (meal_id,)
        )

        if cursor.rowcount > 0:

            connection.commit()

            flash(
                "Meal deleted successfully!",
                "success"
            )

        else:

            connection.rollback()

            flash(
                "Meal not found.",
                "error"
            )

    except Exception as e:

        connection.rollback()

        flash(
            "Could not delete meal: " + str(e),
            "error"
        )

    finally:

        cursor.close()
        connection.close()

    return redirect(
        url_for("admin_dashboard")
    )


# ==========================================
# USER MANAGEMENT
# ==========================================

@app.route("/admin/users")
def admin_users():

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash(
            "Access denied. Admin login required.",
            "error"
        )

        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                user_id,
                username,
                email,
                role,
                created_at
            FROM users
            ORDER BY user_id DESC
            """
        )

        users = cursor.fetchall()

    finally:

        cursor.close()
        connection.close()

    return render_template(
        "admin_users.html",
        users=users
    )


# ==========================================
# ADMIN RECOMMENDATION MANAGEMENT
# ==========================================

@app.route("/admin/recommendations")
def admin_recommendations():

    if (
        "user_id" not in session
        or session.get("role") != "admin"
    ):

        flash(
            "Access denied. Admin login required.",
            "error"
        )

        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                r.recommendation_id,
                r.user_id,
                u.username,
                m.meal_name,
                r.meal_type,
                r.recommended_at
            FROM recommendations r
            INNER JOIN users u
                ON r.user_id = u.user_id
            INNER JOIN meals m
                ON r.meal_id = m.meal_id
            ORDER BY r.recommended_at DESC
            """
        )

        recommendations = cursor.fetchall()

    finally:

        cursor.close()
        connection.close()

    return render_template(
        "admin_recommendations.html",
        recommendations=recommendations
    )


# ==========================================
# MEAL RECOMMENDATIONS AND DAILY MEAL PLAN
# ==========================================

@app.route("/recommendations")
def recommendations():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    user_id = session["user_id"]

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT
                diet_type,
                budget_type,
                budget_amount,
                allergies,
                meal_routine
            FROM user_profiles
            WHERE user_id = %s
            """,
            (user_id,)
        )

        profile = cursor.fetchone()

    finally:

        cursor.close()
        connection.close()

    if not profile or profile.get("budget_amount") is None:

        flash(
            "Please complete your profile and save your budget first.",
            "error"
        )

        return redirect(
            url_for("profile")
        )

    if float(profile["budget_amount"]) <= 0:

        flash(
            "Please enter a budget greater than zero.",
            "error"
        )

        return redirect(
            url_for("profile")
        )

    if not profile.get("diet_type"):

        flash(
            "Please select your diet preference in your profile.",
            "error"
        )

        return redirect(
            url_for("profile")
        )

    # ==========================================
    # 1. CALCULATE DAILY BUDGET
    # ==========================================

    budget = float(profile["budget_amount"])

    budget_type = (
        profile.get("budget_type") or "Daily"
    ).strip().lower()

    if budget_type == "daily":

        daily_budget = budget

    elif budget_type == "weekly":

        daily_budget = budget / 7

    elif budget_type == "monthly":

        daily_budget = budget / 30

    else:

        daily_budget = budget

    # ==========================================
    # 2. SELECT MEAL TYPES FROM MEAL ROUTINE
    # ==========================================

    meal_routine = (
        profile.get("meal_routine") or "3 Meals"
    ).strip().lower()

    if meal_routine == "2 meals":

        meal_types = [
            "Breakfast",
            "Lunch"
        ]

    elif meal_routine == "3 meals":

        meal_types = [
            "Breakfast",
            "Lunch",
            "Dinner"
        ]

    elif meal_routine == "3 meals + snacks":

        meal_types = [
            "Breakfast",
            "Lunch",
            "Dinner",
            "Snack"
        ]

    else:

        meal_types = [
            "Breakfast",
            "Lunch",
            "Dinner",
            "Snack"
        ]

    # ==========================================
    # 3. GENERATE KNN CANDIDATES FOR EACH CATEGORY
    # ==========================================

    candidates_by_type = {}
    all_recommendations = []

    try:

        for meal_type in meal_types:

            results = recommend_meals(
                meal_type=meal_type,
                diet_preference=profile["diet_type"],
                maximum_budget=daily_budget,
                number_of_recommendations=3,
                user_allergies=profile.get("allergies")
            )

            if results is not None and not results.empty:

                meal_records = results.to_dict(
                    orient="records"
                )

                candidates_by_type[meal_type] = meal_records

                all_recommendations.extend(
                    meal_records
                )

            else:

                candidates_by_type[meal_type] = []

    except Exception as e:

        flash(
            "Could not generate recommendations: " + str(e),
            "error"
        )

        return redirect(
            url_for("profile")
        )

    # ==========================================
    # 4. SELECT MEALS AND CHECK DAILY BUDGET
    # ==========================================

    meal_plan = []
    missing_meal_types = []

    required_meal_types = [
        meal_type
        for meal_type in meal_types
        if meal_type.lower() != "snack"
    ]

    meal_plan, budget_exceeded = choose_meal_combination(
        candidates_by_type,
        required_meal_types,
        daily_budget
    )

    if meal_plan is None:

        meal_plan = []

        missing_meal_types = [
            meal_type
            for meal_type in required_meal_types
            if not candidates_by_type.get(meal_type)
        ]

    # Add snack only if it fits in the remaining budget.
    if "Snack" in meal_types and meal_plan:

        main_meal_cost = sum(
            get_meal_cost(meal)
            for meal in meal_plan
        )

        snack_options = candidates_by_type.get(
            "Snack", []
        )

        for snack in snack_options:

            if (
                main_meal_cost + get_meal_cost(snack)
                <= daily_budget
            ):

                meal_plan.append(snack)

                break

    total_selected_cost = sum(
        get_meal_cost(meal)
        for meal in meal_plan
    )

    budget_exceeded = (
        total_selected_cost > daily_budget
    )

    # ==========================================
    # 5. REMOVE DUPLICATE RECOMMENDATIONS
    # ==========================================

    unique_recommendations = {
        int(meal["meal_id"]): meal
        for meal in all_recommendations
    }

    final_recommendations = list(
        unique_recommendations.values()
    )

    # ==========================================
    # 6. CALCULATE DAILY NUTRITION TOTALS
    # ==========================================

    total_cost = 0
    total_calories = 0
    total_protein = 0
    total_carbs = 0
    total_fat = 0

    for meal in meal_plan:

        total_cost += get_meal_cost(meal)

        total_calories += float(
            meal.get("calories_kcal") or 0
        )

        total_protein += float(
            meal.get("protein_g") or 0
        )

        total_carbs += float(
            meal.get("carbohydrates_g") or 0
        )

        total_fat += float(
            meal.get("fat_g") or 0
        )

    remaining_budget = daily_budget - total_cost

    # ==========================================
    # 7. SAVE RECOMMENDATION HISTORY
    # ==========================================

    connection = get_db_connection()
    cursor = connection.cursor()

    try:

        for meal in final_recommendations:

            meal_id = int(meal["meal_id"])
            meal_type = meal["meal_type"]

            cursor.execute(
                """
                SELECT recommendation_id
                FROM recommendations
                WHERE user_id = %s
                  AND meal_id = %s
                  AND meal_type = %s
                  AND DATE(recommended_at) = CURDATE()
                LIMIT 1
                """,
                (
                    user_id,
                    meal_id,
                    meal_type
                )
            )

            existing = cursor.fetchone()

            if not existing:

                cursor.execute(
                    """
                    INSERT INTO recommendations (
                        user_id,
                        meal_id,
                        meal_type
                    )
                    VALUES (%s, %s, %s)
                    """,
                    (
                        user_id,
                        meal_id,
                        meal_type
                    )
                )

        connection.commit()

    except Exception as e:

        connection.rollback()

        flash(
            "Meal plan generated, but recommendation history "
            "could not be saved: " + str(e),
            "error"
        )

    finally:

        cursor.close()
        connection.close()

    # ==========================================
    # 8. DISPLAY PERSONALIZED MEAL PLAN
    # ==========================================

    if budget_exceeded:

        flash(
            f"Warning: Your selected meal plan costs Rs. "
            f"{total_cost:.2f}, which exceeds your daily budget "
            f"of Rs. {daily_budget:.2f}.",
            "error"
        )

    if missing_meal_types:

        flash(
            "No suitable meals were available for: "
            + ", ".join(missing_meal_types),
            "error"
        )

    return render_template(
        "recommendations.html",
        recommendations=final_recommendations,
        meal_plan=meal_plan,
        total_cost=total_cost,
        total_calories=total_calories,
        total_protein=total_protein,
        total_carbs=total_carbs,
        total_fat=total_fat,
        daily_budget=daily_budget,
        remaining_budget=remaining_budget,
        meal_routine=profile.get("meal_routine"),
        budget_type=profile.get("budget_type") or "Daily",
        budget_amount=budget
    )


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("home")
    )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=True)
