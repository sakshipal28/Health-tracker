#!/usr/bin/env python3

"""
Personal Health Tracker - GUI Version

Features:
- User-friendly interface
- BMI calculation
- BMR calculation
- Daily calorie estimation
- Water intake estimate
- Input validation
- Save and view health history
- BMI trend chart
"""

import os
import csv
import math
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_OK = True
except ImportError:
    MATPLOTLIB_OK = False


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
    "Sedentary": 1.2,
    "Lightly Active": 1.375,
    "Moderately Active": 1.55,
    "Very Active": 1.725,
    "Extra Active": 1.9
}


def create_data_folder():
    os.makedirs(DATA_FOLDER, exist_ok=True)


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
    return "Obesity range"


def calculate_bmr(weight, height, age, gender):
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
    return weight * 0.035


def validate_number(value, label, minimum, maximum):
    try:
        number = float(value)

        if not math.isfinite(number):
            raise ValueError

        if not minimum <= number <= maximum:
            raise ValueError(
                f"{label} must be between {minimum} and {maximum}."
            )

        return number

    except ValueError:
        raise ValueError(
            f"Please enter a valid {label} "
            f"between {minimum} and {maximum}."
        )


def read_history():
    if not os.path.exists(HISTORY_FILE):
        return []

    with open(
        HISTORY_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames or not set(FIELDS).issubset(reader.fieldnames):
            raise ValueError(
                "Your existing health history uses an older format. "
                "Please back up the old CSV and rename it to "
                "health_history_old.csv before starting a new history."
            )

        return list(reader)


def save_history(record):
    create_data_folder()

    file_exists = os.path.exists(HISTORY_FILE)

    if file_exists and os.path.getsize(HISTORY_FILE) > 0:
        read_history()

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


class HealthTrackerApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Personal Health Tracker")
        self.geometry("850x650")
        self.minsize(800, 600)

        self.last_record = None

        self.create_variables()
        self.build_interface()

    def create_variables(self):

        self.name_var = tk.StringVar()
        self.age_var = tk.StringVar()
        self.gender_var = tk.StringVar(value="Female")
        self.height_var = tk.StringVar()
        self.weight_var = tk.StringVar()

        self.activity_var = tk.StringVar(
            value="Lightly Active"
        )

        self.status_var = tk.StringVar(
            value="Enter your details to get started."
        )

    def build_interface(self):

        heading = ttk.Label(
            self,
            text="Personal Health Tracker",
            font=("Segoe UI", 22, "bold")
        )

        heading.pack(pady=(18, 4))

        subtitle = ttk.Label(
            self,
            text="Understand your health with simple estimates."
        )

        subtitle.pack(pady=(0, 15))

        container = ttk.Frame(self, padding=15)
        container.pack(fill="both", expand=True)

        form = ttk.LabelFrame(
            container,
            text="Personal Details",
            padding=15
        )

        form.pack(fill="x", pady=5)

        self.add_field(form, "Name (optional)", self.name_var, 0)

        self.add_field(form, "Age (20-120)", self.age_var, 1)

        ttk.Label(form, text="BMR formula").grid(
            row=2, column=0, sticky="w", pady=7
        )

        ttk.Combobox(
            form,
            textvariable=self.gender_var,
            values=["Female", "Male"],
            state="readonly",
            width=25
        ).grid(row=2, column=1, sticky="w", pady=7)

        self.add_field(
            form,
            "Height in cm (100-250)",
            self.height_var,
            3
        )

        self.add_field(
            form,
            "Weight in kg (20-300)",
            self.weight_var,
            4
        )

        ttk.Label(form, text="Activity Level").grid(
            row=5, column=0, sticky="w", pady=7
        )

        ttk.Combobox(
            form,
            textvariable=self.activity_var,
            values=list(ACTIVITY_LEVELS.keys()),
            state="readonly",
            width=25
        ).grid(row=5, column=1, sticky="w", pady=7)

        buttons = ttk.Frame(container)
        buttons.pack(pady=15)

        ttk.Button(
            buttons,
            text="Calculate",
            command=self.calculate
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Save Record",
            command=self.save_record
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="View History",
            command=self.view_history
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="BMI Chart",
            command=self.show_chart
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons,
            text="Clear",
            command=self.clear_form
        ).pack(side="left", padx=5)

        results = ttk.LabelFrame(
            container,
            text="Your Health Summary",
            padding=12
        )

        results.pack(fill="both", expand=True, pady=5)

        self.result_text = tk.Text(
            results,
            height=12,
            wrap="word",
            font=("Segoe UI", 11),
            padx=10,
            pady=10
        )

        self.result_text.pack(fill="both", expand=True)

        status = ttk.Label(
            self,
            textvariable=self.status_var,
            anchor="w"
        )

        status.pack(fill="x", padx=15, pady=10)

    def add_field(self, parent, label, variable, row):

        ttk.Label(
            parent,
            text=label
        ).grid(
            row=row,
            column=0,
            sticky="w",
            pady=7
        )

        ttk.Entry(
            parent,
            textvariable=variable,
            width=28
        ).grid(
            row=row,
            column=1,
            sticky="w",
            pady=7
        )

    def get_user_details(self):

        age = validate_number(
            self.age_var.get(),
            "age",
            20,
            120
        )

        height = validate_number(
            self.height_var.get(),
            "height",
            100,
            250
        )

        weight = validate_number(
            self.weight_var.get(),
            "weight",
            20,
            300
        )

        return {
            "name": self.name_var.get().strip(),
            "age": int(age),
            "gender": self.gender_var.get(),
            "height": height,
            "weight": weight,
            "activity": self.activity_var.get()
        }

    def calculate(self):

        try:
            details = self.get_user_details()

        except ValueError as error:
            messagebox.showerror(
                "Check Your Details",
                str(error)
            )
            return

        bmi = calculate_bmi(
            details["weight"],
            details["height"]
        )

        category = get_bmi_category(bmi)

        bmr = calculate_bmr(
            details["weight"],
            details["height"],
            details["age"],
            details["gender"]
        )

        tdee = calculate_tdee(
            bmr,
            ACTIVITY_LEVELS[details["activity"]]
        )

        water = estimate_water(details["weight"])

        self.last_record = {
            "date": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "name": details["name"],
            "age": details["age"],
            "gender_basis": details["gender"],
            "height_cm": round(details["height"], 1),
            "weight_kg": round(details["weight"], 1),
            "bmi": round(bmi, 2),
            "bmi_category": category,
            "bmr": round(bmr, 2),
            "tdee": round(tdee, 2),
            "water_liters": round(water, 2),
            "activity_level": details["activity"]
        }

        self.result_text.delete("1.0", tk.END)

        summary = f"""
Hello {details['name'] or 'there'}!

Here is your health summary:

Age: {details['age']} years
Height: {details['height']} cm
Weight: {details['weight']} kg

BMI: {bmi:.2f}
BMI Category: {category}

Estimated BMR: {bmr:.0f} kcal/day
Estimated Daily Energy Needs: {tdee:.0f} kcal/day

Approximate Water Estimate: {water:.2f} litres/day

Activity Level: {details['activity']}

IMPORTANT:
BMI is a screening measure, not a diagnosis.
Calorie and water figures are estimates.
Individual needs may vary.
"""

        self.result_text.insert(
            tk.END,
            summary.strip()
        )

        self.status_var.set(
            "Calculation complete. You can now save your record."
        )

    def save_record(self):

        if self.last_record is None:
            messagebox.showwarning(
                "No Calculation",
                "Please calculate your health details first."
            )
            return

        try:
            current_details = self.get_user_details()

            expected = self.last_record

            if (
                current_details["name"] != expected["name"]
                or current_details["age"] != expected["age"]
                or current_details["gender"] != expected["gender_basis"]
                or current_details["height"] != expected["height_cm"]
                or current_details["weight"] != expected["weight_kg"]
                or current_details["activity"] != expected["activity_level"]
            ):
                messagebox.showwarning(
                    "Details Changed",
                    "Your details have changed. Please calculate again before saving."
                )
                self.last_record = None
                return

            save_history(self.last_record)

            messagebox.showinfo(
                "Success",
                "Your health record has been saved successfully!"
            )

            self.status_var.set(
                "Health record saved successfully."
            )

        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror(
                "Save Error",
                str(error)
            )

    def view_history(self):

        try:
            records = read_history()

        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror(
                "History Error",
                str(error)
            )
            return

        if not records:
            messagebox.showinfo(
                "No History",
                "No saved records found yet."
            )
            return

        window = tk.Toplevel(self)
        window.title("Health History")
        window.geometry("950x400")

        columns = (
            "date",
            "name",
            "weight_kg",
            "bmi",
            "bmi_category",
            "tdee"
        )

        table = ttk.Treeview(
            window,
            columns=columns,
            show="headings"
        )

        headings = {
            "date": "Date",
            "name": "Name",
            "weight_kg": "Weight (kg)",
            "bmi": "BMI",
            "bmi_category": "Category",
            "tdee": "Daily Calories"
        }

        for column in columns:
            table.heading(
                column,
                text=headings[column]
            )

            table.column(
                column,
                width=140,
                anchor="center"
            )

        for record in records:
            table.insert(
                "",
                tk.END,
                values=[
                    record.get(column, "")
                    for column in columns
                ]
            )

        table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

    def show_chart(self):

        if not MATPLOTLIB_OK:
            messagebox.showwarning(
                "Chart Unavailable",
                "Install matplotlib using: pip install matplotlib"
            )
            return

        try:
            records = read_history()

        except (OSError, ValueError, csv.Error) as error:
            messagebox.showerror(
                "History Error",
                str(error)
            )
            return

        dates = []
        bmi_values = []

        for record in records:
            try:
                dates.append(
                    datetime.strptime(
                        record["date"],
                        "%Y-%m-%d %H:%M:%S"
                    )
                )

                bmi_values.append(
                    float(record["bmi"])
                )

            except (ValueError, KeyError):
                continue

        if not dates:
            messagebox.showinfo(
                "No Data",
                "There are no valid BMI records to display."
            )
            return

        plt.figure(figsize=(9, 5))

        plt.plot(
            dates,
            bmi_values,
            marker="o"
        )

        plt.title("BMI History")
        plt.xlabel("Date")
        plt.ylabel("BMI")

        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.show()

    def clear_form(self):

        self.name_var.set("")
        self.age_var.set("")
        self.gender_var.set("Female")
        self.height_var.set("")
        self.weight_var.set("")
        self.activity_var.set("Lightly Active")

        self.result_text.delete(
            "1.0",
            tk.END
        )

        self.last_record = None

        self.status_var.set(
            "Form cleared. Enter your details to begin again."
        )


if __name__ == "__main__":

    create_data_folder()

    app = HealthTrackerApp()
    app.mainloop()
