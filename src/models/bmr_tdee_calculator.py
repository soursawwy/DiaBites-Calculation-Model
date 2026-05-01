from dataclasses import dataclass
from typing import Literal, Dict, Any
import json
import sys


Sex = Literal["male", "female"]
ActivityLevel = Literal["sedentary", "light", "moderate", "very_active"]
DiabetesType = Literal["type_1", "type_2", "gestational", "other"]


ACTIVITY_MULTIPLIER = {
    "sedentary": 1.4,
    "light": 1.6,
    "moderate": 1.8,
    "very_active": 2.0,
}


SEX_ALIASES = {
    "male": "male",
    "m": "male",
    "pria": "male",
    "laki-laki": "male",
    "laki_laki": "male",
    "female": "female",
    "f": "female",
    "wanita": "female",
    "perempuan": "female",
}


ACTIVITY_ALIASES = {
    "sedentary": "sedentary",
    "low": "sedentary",
    "rendah": "sedentary",
    "light": "light",
    "ringan": "light",
    "moderate": "moderate",
    "sedang": "moderate",
    "very_active": "very_active",
    "very active": "very_active",
    "high": "very_active",
    "tinggi": "very_active",
    "aktif": "very_active",
}


DIABETES_TYPE_ALIASES = {
    "type_1": "type_1",
    "type 1": "type_1",
    "tipe_1": "type_1",
    "tipe 1": "type_1",
    "type_2": "type_2",
    "type 2": "type_2",
    "tipe_2": "type_2",
    "tipe 2": "type_2",
    "gestational": "gestational",
    "gestasional": "gestational",
    "other": "other",
    "lainnya": "other",
}


@dataclass
class UserProfile:
    age: int
    sex: Sex
    height_cm: float
    weight_kg: float
    diabetes_type: DiabetesType
    activity_level: ActivityLevel


class BMRTDEECalculator:
    def __init__(self, item_budget_ratio: float = 0.10):
        self.item_budget_ratio = item_budget_ratio

    def validate_profile(self, profile: UserProfile) -> None:
        if not 18 <= profile.age <= 100:
            raise ValueError("Age must be between 18 and 100.")

        if not 100 <= profile.height_cm <= 250:
            raise ValueError("Height must be between 100 and 250 cm.")

        if not 30 <= profile.weight_kg <= 300:
            raise ValueError("Weight must be between 30 and 300 kg.")

        if profile.sex not in ["male", "female"]:
            raise ValueError("Sex must be either 'male' or 'female'.")

        if profile.activity_level not in ACTIVITY_MULTIPLIER:
            raise ValueError("Invalid activity level.")

        if profile.diabetes_type not in ["type_1", "type_2", "gestational", "other"]:
            raise ValueError("Invalid diabetes type.")

        if not 0 < self.item_budget_ratio <= 1:
            raise ValueError("Item budget ratio must be greater than 0 and less than or equal to 1.")

    def calculate_bmr(self, profile: UserProfile) -> float:
        bmr = (
            10 * profile.weight_kg
            + 6.25 * profile.height_cm
            - 5 * profile.age
        )

        if profile.sex == "male":
            return bmr + 5

        return bmr - 161

    def calculate_tdee(self, bmr: float, activity_level: ActivityLevel) -> float:
        return bmr * ACTIVITY_MULTIPLIER[activity_level]

    def calculate_single_item_budget(self, tdee: float) -> float:
        return tdee * self.item_budget_ratio

    def calculate(self, profile: UserProfile) -> Dict[str, Any]:
        self.validate_profile(profile)

        bmr = self.calculate_bmr(profile)
        tdee = self.calculate_tdee(bmr, profile.activity_level)
        single_item_budget = self.calculate_single_item_budget(tdee)

        warnings = []

        if profile.diabetes_type == "gestational":
            warnings.append(
                "Gestational diabetes may require pregnancy-specific nutrition guidance."
            )

        return {
            "user_profile": {
                "age": profile.age,
                "sex": profile.sex,
                "height_cm": profile.height_cm,
                "weight_kg": profile.weight_kg,
                "diabetes_type": profile.diabetes_type,
                "activity_level": profile.activity_level,
            },
            "energy_estimation": {
                "bmr_kcal_per_day": round(bmr),
                "tdee_kcal_per_day": round(tdee),
                "single_item_calorie_budget_kcal": round(single_item_budget),
                "activity_multiplier": ACTIVITY_MULTIPLIER[profile.activity_level],
                "item_budget_ratio": self.item_budget_ratio,
            },
            "method": {
                "bmr_formula": "Mifflin-St Jeor Equation",
                "tdee_formula": "BMR x activity multiplier",
                "single_item_budget_formula": "TDEE x item budget ratio",
            },
            "warnings": warnings,
            "disclaimer": (
                "This calculation is an estimate and is not a substitute "
                "for professional medical advice."
            ),
        }


def normalize_value(value: Any, aliases: Dict[str, str], field_name: str) -> str:
    if value is None:
        raise ValueError(f"{field_name} is required.")

    normalized = str(value).strip().lower()

    if normalized not in aliases:
        valid_values = sorted(set(aliases.keys()))
        raise ValueError(f"Invalid {field_name}. Accepted values: {valid_values}")

    return aliases[normalized]


def profile_from_json(payload: Dict[str, Any]) -> UserProfile:
    required_fields = [
        "age",
        "sex",
        "height_cm",
        "weight_kg",
        "diabetes_type",
        "activity_level",
    ]

    missing_fields = [
        field for field in required_fields
        if field not in payload or payload[field] in [None, ""]
    ]

    if missing_fields:
        raise ValueError(f"Missing required fields: {missing_fields}")

    sex = normalize_value(payload["sex"], SEX_ALIASES, "sex")
    activity_level = normalize_value(
        payload["activity_level"],
        ACTIVITY_ALIASES,
        "activity_level",
    )
    diabetes_type = normalize_value(
        payload["diabetes_type"],
        DIABETES_TYPE_ALIASES,
        "diabetes_type",
    )

    return UserProfile(
        age=int(payload["age"]),
        sex=sex,
        height_cm=float(payload["height_cm"]),
        weight_kg=float(payload["weight_kg"]),
        diabetes_type=diabetes_type,
        activity_level=activity_level,
    )


def calculate_from_json(payload: Dict[str, Any]) -> Dict[str, Any]:
    try:
        item_budget_ratio = float(payload.get("item_budget_ratio", 0.10))

        profile = profile_from_json(payload)
        calculator = BMRTDEECalculator(item_budget_ratio=item_budget_ratio)

        result = calculator.calculate(profile)

        return {
            "success": True,
            "data": result,
        }

    except (ValueError, TypeError, KeyError) as error:
        return {
            "success": False,
            "error": {
                "type": error.__class__.__name__,
                "message": str(error),
            },
        }


def main() -> None:
    raw_input = sys.stdin.read().strip()

    if raw_input:
        payload = json.loads(raw_input)
    else:
        payload = {
            "age": 22,
            "sex": "male",
            "height_cm": 170,
            "weight_kg": 65,
            "diabetes_type": "type_2",
            "activity_level": "moderate",
            "item_budget_ratio": 0.10,
        }

    response = calculate_from_json(payload)

    print(json.dumps(response, indent=2))


if __name__ == "__main__":
    main()