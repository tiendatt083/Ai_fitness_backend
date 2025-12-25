"""
Health calculation utilities.

Provides rule-based calculations for:
- BMI
- BMR (Harris-Benedict)
- TDEE
- Target calories based on goal
"""

from typing import Dict


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m**2), 2)


def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """
    Harris-Benedict BMR estimation.
    """
    if gender.lower() == "male":
        bmr = 88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age)
    else:
        bmr = 447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age)
    return round(bmr, 2)


def activity_multiplier(activity_level: str) -> float:
    """
    Map activity level to multiplier.
    """
    mapping = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
    }
    return mapping.get(activity_level.lower(), 1.2)


def calculate_tdee(bmr: float, activity_level: str) -> float:
    return round(bmr * activity_multiplier(activity_level), 2)


def target_calories(tdee: float, goal: str) -> float:
    """
    Adjust TDEE for goal:
    - lose: 15% deficit
    - maintain: same
    - gain: 10% surplus
    """
    goal_lower = goal.lower()
    if goal_lower == "lose":
        return round(tdee * 0.85, 2)
    if goal_lower == "gain":
        return round(tdee * 1.1, 2)
    return round(tdee, 2)


def body_status_from_bmi(bmi: float) -> str:
    if bmi < 18.5:
        return "Underweight"
    if 18.5 <= bmi < 25:
        return "Normal weight"
    if 25 <= bmi < 30:
        return "Overweight"
    return "Obese"


def analyze_body(payload: Dict) -> Dict:
    """
    Compute health metrics from the incoming payload.
    """
    bmi = calculate_bmi(payload["weight"], payload["height"])
    bmr = calculate_bmr(payload["weight"], payload["height"], payload["age"], payload["gender"])
    tdee = calculate_tdee(bmr, payload["activity_level"])
    target = target_calories(tdee, payload["goal"])
    return {
        "bmi": bmi,
        "bmr": bmr,
        "tdee": tdee,
        "target_calories": target,
        "body_status": body_status_from_bmi(bmi),
    }


