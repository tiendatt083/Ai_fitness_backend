"""
Route for AI-generated meal plans.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth.jwt_handler import get_current_user_id
from database import get_db
from models.history import MealHistory
from services.ai_prompt import generate_ai_json

router = APIRouter(prefix="/generate-meal", tags=["meal"])


class MealRequest(BaseModel):
    goal: str = Field(..., description="lose|maintain|gain")
    dietary_preference: str = Field(
        "balanced", description="balanced|vegetarian|vegan|keto|paleo etc."
    )
    days: int = Field(1, description="1 or 7 day plan")


@router.post("")
def generate_meal(
    payload: MealRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Return a 1-day or 7-day meal plan. Uses Gemini AI when available, otherwise returns mock data.
    Saves the plan to database for history tracking.
    """
    prompt = (
        "Generate a structured JSON meal plan. For each day include meals with: "
        "meal_time, dish_name, calories, protein, carbs, fat, recipe. "
        f"Goal: {payload.goal}. Preference: {payload.dietary_preference}. "
        f"Days: {payload.days}. Return ONLY valid JSON."
    )

    # Diverse meal library
    meal_templates = [
        {
            "Breakfast": [
                {"dish_name": "Yến mạch với quả mọng", "calories": 350, "protein": 15, "carbs": 50, "fat": 10, "recipe": "Nấu yến mạch, thêm quả mọng và sữa chua."},
                {"dish_name": "Trứng ốp la với bánh mì", "calories": 400, "protein": 20, "carbs": 35, "fat": 18, "recipe": "Chiên 2 quả trứng, ăn kèm bánh mì nướng."},
                {"dish_name": "Sinh tố protein", "calories": 320, "protein": 25, "carbs": 40, "fat": 8, "recipe": "Xay chuối, whey protein, sữa, và hạt chia."},
                {"dish_name": "Bánh pancake protein", "calories": 380, "protein": 22, "carbs": 45, "fat": 12, "recipe": "Làm bánh với bột protein, trứng, và sữa."},
            ],
            "Lunch": [
                {"dish_name": "Salad gà nướng", "calories": 500, "protein": 40, "carbs": 35, "fat": 18, "recipe": "Gà nướng, rau xanh, cà chua, dầu olive."},
                {"dish_name": "Cơm gà xối mỡ", "calories": 550, "protein": 35, "carbs": 60, "fat": 15, "recipe": "Gà luộc, cơm trắng, rau luộc."},
                {"dish_name": "Bánh mì thịt nướng", "calories": 480, "protein": 30, "carbs": 50, "fat": 16, "recipe": "Thịt nướng, bánh mì, rau sống."},
                {"dish_name": "Bún chả cá", "calories": 420, "protein": 28, "carbs": 55, "fat": 10, "recipe": "Bún, chả cá, rau sống, nước mắm."},
            ],
            "Dinner": [
                {"dish_name": "Cá hồi với quinoa", "calories": 600, "protein": 45, "carbs": 45, "fat": 22, "recipe": "Nướng cá hồi, nấu quinoa, rau củ hấp."},
                {"dish_name": "Thịt bò xào rau", "calories": 580, "protein": 42, "carbs": 40, "fat": 25, "recipe": "Xào thịt bò với ớt chuông, bông cải."},
                {"dish_name": "Tôm sốt cà chua", "calories": 520, "protein": 38, "carbs": 50, "fat": 18, "recipe": "Tôm sốt cà chua, cơm gạo lứt."},
                {"dish_name": "Ức gà nướng khoai lang", "calories": 540, "protein": 48, "carbs": 55, "fat": 12, "recipe": "Ức gà nướng, khoai lang nướng, rau luộc."},
            ],
        },
        {
            "Breakfast": [
                {"dish_name": "Cháo yến mạch trái cây", "calories": 340, "protein": 18, "carbs": 55, "fat": 8, "recipe": "Nấu cháo yến mạch, thêm táo và quế."},
                {"dish_name": "Bánh mì bơ đậu phộng", "calories": 390, "protein": 16, "carbs": 42, "fat": 16, "recipe": "Bánh mì nguyên cám, bơ đậu phộng, chuối."},
            ],
            "Lunch": [
                {"dish_name": "Bánh mì kẹp thịt gà", "calories": 510, "protein": 32, "carbs": 52, "fat": 17, "recipe": "Bánh mì, ức gà, rau sống, sốt."},
                {"dish_name": "Phở bò", "calories": 480, "protein": 30, "carbs": 58, "fat": 12, "recipe": "Phở, thịt bò, rau thơm."},
            ],
            "Dinner": [
                {"dish_name": "Cá basa nướng rau củ", "calories": 560, "protein": 40, "carbs": 48, "fat": 20, "recipe": "Cá basa nướng, rau củ nướng."},
                {"dish_name": "Thịt heo kho tàu", "calories": 590, "protein": 35, "carbs": 60, "fat": 22, "recipe": "Thịt heo kho, cơm, canh chua."},
            ],
        },
    ]

    import random
    mock_plan = {
        "days": [
            {
                "day": f"Ngày {i + 1}",
                "meals": [
                    {
                        "meal_time": "Bữa sáng",
                        **random.choice(meal_templates[i % len(meal_templates)]["Breakfast"]),
                    },
                    {
                        "meal_time": "Bữa trưa",
                        **random.choice(meal_templates[i % len(meal_templates)]["Lunch"]),
                    },
                    {
                        "meal_time": "Bữa tối",
                        **random.choice(meal_templates[i % len(meal_templates)]["Dinner"]),
                    },
                ],
            }
            for i in range(payload.days)
        ]
    }

    result = generate_ai_json(prompt, mock_plan)
    
    # Save meal plan to database
    meal_history = MealHistory(
        user_id=user_id,
        plan_data=result,
        goal=payload.goal,
        dietary_preference=payload.dietary_preference,
        days=payload.days
    )
    db.add(meal_history)
    db.commit()
    
    return result


