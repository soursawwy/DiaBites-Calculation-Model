
from src.models.bmr_tdee_calculator import UserProfile, BMRTDEECalculator


def test_bmr_tdee_calculation_for_male_user():
    profile = UserProfile(
        age=22,
        sex="male",
        height_cm=170,
        weight_kg=65,
        diabetes_type="type_2",
        activity_level="moderate",
    )

    calculator = BMRTDEECalculator()
    result = calculator.calculate(profile)

    assert result["bmr_kcal_per_day"] == 1608
    assert result["tdee_kcal_per_day"] == 2894
    assert result["single_item_calorie_budget_kcal"] == 289