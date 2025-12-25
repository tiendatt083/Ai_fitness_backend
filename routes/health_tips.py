"""
Route for AI-generated health tips.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from auth.jwt_handler import get_current_user_id
from services.ai_prompt import generate_ai_json

router = APIRouter(prefix="/generate-health-tips", tags=["health_tips"])


class TipsRequest(BaseModel):
    goal: str = Field(..., description="lose|maintain|gain")
    activity_level: str = Field(..., description="sedentary|light|moderate|active|very_active")


@router.post("")
def generate_tips(payload: TipsRequest, user_id: int = Depends(get_current_user_id)):
    """
    Return concise training, nutrition, and lifestyle tips.
    """
    _ = user_id
    prompt = (
        "Provide JSON with keys training_advice, nutrition_advice, lifestyle_habits. "
        f"Goal: {payload.goal}. Activity: {payload.activity_level}. "
        "Keep items concise bullet-like sentences. Return ONLY JSON."
    )

    mock_tips = {
        "training_advice": [
            "Prioritize compound lifts 3-4x/week.",
            "Add progressive overload weekly.",
        ],
        "nutrition_advice": [
            "Aim for 1.6-2.2g protein per kg body weight.",
            "Distribute protein across 3-4 meals.",
        ],
        "lifestyle_habits": [
            "Sleep 7-9 hours nightly.",
            "Walk 7k-10k steps daily.",
            "Hydrate with 2-3L water.",
        ],
    }

    return generate_ai_json(prompt, mock_tips)


