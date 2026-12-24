#!/usr/bin/env python3

"""
Personal Health Tracker
A simple and user-friendly health calculator.

Features:
- BMI calculation
- BMR calculation
- Daily calorie estimation (TDEE)
- Water intake estimation
- Input validation
- Save and view health history
"""

import os
import csv
import math
from datetime import datetime


DATA_FOLDER = "data"
HISTORY_FILE = os.path.join(DATA_FOLDER, "health_history.csv")

FIELDS = [
    "date",
    "name",
    "age",
    "gender_basis",
    "height_cm",
    "weight_kg",
    "bmi",
    "bmi_category",
    "bmr",
    "tdee",
    "water_liters",
    "activity_level"
]


ACTIVITY_LEVELS = {
    "1": ("Sedentary", 1.2),
    "2": ("Lightly Active", 1.375),
    "3": ("Moderately Active", 1.55),
    "4": ("Very Active", 1.725),
    "5": ("Extra Active", 1.9)
}


def create_data_folder():
    os.makedirs(DATA_FOLDER, exist_ok=True)


def get_number(message, minimum, maximum):
    while True:
        try:
            value = float(input(message))

            if not math.isfinite(value):
                print("Please enter a valid number.")
                continue

            if minimum <= value <= maximum:
                return value

            print(
                f"Please enter a value between "
                f"{minimum} and {maximum}."
            )

        except ValueError:
            print("Invalid input. Please enter a number.")


def get_integer(message, minimum, maximum):
    while True:
        try:
            value = int(input(message))

            if minimum <= value <= maximum:
                return value

            print(
                f"Please enter a value between "
                f"{minimum} and {maximum}."
            )

        except ValueError:
            print("Please enter a valid whole number.")


def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return weight / (height_m ** 2)


def get_bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obesity range"


def calculate_bmr(weight, height, age, gender):
    # Mifflin-St Jeor equation

    if gender == "Male":
        return (
            10 * weight
            + 6.25 * height
            - 5 * age
            + 5
        )

    return (
        10 * weight
        + 6.25 * height
        - 5 * age
        - 161
    )


def calculate_tdee(bmr, activity):
    return bmr * activity


def estimate_water(weight):
    # Approximate estimate, not a medical prescription.
    return weight * 0.035


def choose_gender():
    print("\nWhich formula should be used for BMR?")
    print("1. Male formula")
    print("2. Female formula")

    while True:
        choice = input("Choose 1 or 2: ").strip()

        if choice == "1":
            return "Male"

        if choice == "2":
            return "Female"

        print("Please choose 1 or 2.")


def choose_activity():
    print("\nChoose your activity level:")

    for key, (label, multiplier) in ACTIVITY_LEVELS.items():
        print(f"{key}. {label}")

    while True:
        choice = input("Enter your choice (1-5): ").strip()

        if choice in ACTIVITY_LEVELS:
            return ACTIVITY_LEVELS[choice]

        print("Please select a number from 1 to 5.")


def save_history(record):
    create_data_folder()

    file_exists = os.path.exists(HISTORY_FILE)

    try:
        with open(
            HISTORY_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=FIELDS
            )

            if not file_exists or os.path.getsize(HISTORY_FILE) == 0:
                writer.writeheader()

            writer.writerow(record)

        print("\nYour health record has been saved successfully!")

    except OSError as error:
        print(f"\nUnable to save your record: {error}")


def view_history():
    if not os.path.exists(HISTORY_FILE):
        print("\nNo health history found yet.")
        return

    try:
        with open(
            HISTORY_FILE,
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
                print("\nYour existing history uses an older format.")
                print("Please preserve the original file before migrating it.")
                return

            records = list(reader)

        if not records:
            print("\nYour health history is empty.")
            return

        print("\n========== HEALTH HISTORY ==========")

        for record in records:
            print("\nDate:", record["date"])
            print("Name:", record["name"])
            print("BMI:", record["bmi"])
            print("Category:", record["bmi_category"])
            print("Weight:", record["weight_kg"], "kg")
            print("------------------------------------")

    except (OSError, csv.Error) as error:
        print(f"\nUnable to read history: {error}")


def calculate_health():
    print("\n========== HEALTH CALCULATOR ==========")

    name = input("Your name (optional): ").strip()

    age = get_integer(
        "Enter your age (20-120): ",
        20,
        120
    )

    gender = choose_gender()

    height = get_number(
        "Enter your height in cm (100-250): ",
        100,
        250
    )

    weight = get_number(
        "Enter your weight in kg (20-300): ",
        20,
        300
    )

    activity_label, activity_multiplier = choose_activity()

    bmi = calculate_bmi(weight, height)

    category = get_bmi_category(bmi)

    bmr = calculate_bmr(
        weight,
        height,
        age,
        gender
    )

    tdee = calculate_tdee(
        bmr,
        activity_multiplier
    )

    water = estimate_water(weight)

    print("\n========== YOUR RESULTS ==========")

    print(f"Name: {name if name else 'Not provided'}")
    print(f"Age: {age} years")
    print(f"Height: {height:.1f} cm")
    print(f"Weight: {weight:.1f} kg")

    print(f"\nBMI: {bmi:.2f}")
    print(f"BMI Category: {category}")

    print(f"\nEstimated BMR: {bmr:.0f} kcal/day")
    print(f"Estimated Daily Energy Needs: {tdee:.0f} kcal/day")

    print(f"\nApproximate Water Estimate: {water:.2f} litres/day")

    print("\nNote:")
    print("- BMI is only a screening measure, not a diagnosis.")
    print("- Calorie and water figures are estimates.")
    print("- Individual needs can vary.")

    save_choice = input(
        "\nWould you like to save this record? (y/n): "
    ).strip().lower()

    if save_choice == "y":

        record = {
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "name": name,
            "age": age,
            "gender_basis": gender,
            "height_cm": round(height, 1),
            "weight_kg": round(weight, 1),
            "bmi": round(bmi, 2),
            "bmi_category": category,
            "bmr": round(bmr, 2),
            "tdee": round(tdee, 2),
            "water_liters": round(water, 2),
            "activity_level": activity_label
        }

        save_history(record)

    else:
        print("\nRecord was not saved.")


def main():

    while True:

        print("\n================================")
        print("       PERSONAL HEALTH TRACKER")
        print("================================")

        print("1. Calculate Health Details")
        print("2. View Previous History")
        print("3. Exit")

        choice = input("\nEnter your choice (1-3): ").strip()

        if choice == "1":
            calculate_health()

        elif choice == "2":
            view_history()

        elif choice == "3":
            print("\nThank you for using Health Tracker!")
            break

        else:
            print("\nInvalid choice. Please try again.")


if __name__ == "__main__":
    main()




