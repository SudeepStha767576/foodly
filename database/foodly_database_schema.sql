-- Foodly: AI Meal Planner Recommendation System
-- MySQL database schema reference
-- This file describes the four main tables used by the project.

CREATE DATABASE IF NOT EXISTS foodly_db;
USE foodly_db;

-- 1. Users: stores login credentials and account role.
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    role ENUM('user', 'admin') NOT NULL DEFAULT 'user'
) ENGINE=InnoDB;

-- 2. User profiles: stores information used to personalize meal plans.
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id INT PRIMARY KEY,
    age INT,
    gender VARCHAR(30),
    height DECIMAL(5,2),
    weight DECIMAL(5,2),
    health_goal VARCHAR(100),
    diet_type VARCHAR(50),
    preferred_foods TEXT,
    disliked_foods TEXT,
    allergies TEXT,
    budget_type VARCHAR(30),
    budget_amount DECIMAL(10,2),
    activity_level VARCHAR(50),
    meal_routine VARCHAR(100),
    CONSTRAINT fk_user_profiles_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- 3. Meals: stores meal details and nutritional information.
CREATE TABLE IF NOT EXISTS meals (
    meal_id INT AUTO_INCREMENT PRIMARY KEY,
    meal_name VARCHAR(150) NOT NULL,
    meal_type VARCHAR(50) NOT NULL,
    diet_type VARCHAR(50),
    ingredients TEXT,
    estimated_cost DECIMAL(10,2),
    serving_size VARCHAR(100),
    allergens TEXT,
    calories_kcal DECIMAL(10,2),
    protein_g DECIMAL(10,2),
    carbohydrates_g DECIMAL(10,2),
    fat_g DECIMAL(10,2)
) ENGINE=InnoDB;

-- 4. Recommendations: records meals recommended to each user.
CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    meal_id INT NOT NULL,
    meal_type VARCHAR(50),
    recommended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_recommendations_user
        FOREIGN KEY (user_id) REFERENCES users(user_id)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_recommendations_meal
        FOREIGN KEY (meal_id) REFERENCES meals(meal_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB;

-- Relationships:
-- users (1) -------- (0..1) user_profiles
-- users (1) -------- (many) recommendations
-- meals (1) -------- (many) recommendations
