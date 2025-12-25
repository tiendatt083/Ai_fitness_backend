"""
Route for body analysis metrics.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth.jwt_handler import get_current_user_id
from database import get_db
from models.history import BodyMeasurement
from services.health_calculator import analyze_body
from services.ai_prompt import generate_ai_json

router = APIRouter(prefix="/analyze-body", tags=["analysis"])


class AnalyzeRequest(BaseModel):
    height: float = Field(..., description="Height in cm")
    weight: float = Field(..., description="Weight in kg")
    age: int
    gender: str
    activity_level: str = Field(..., description="sedentary|light|moderate|active|very_active")
    goal: str = Field(..., description="lose|maintain|gain")


@router.post("")
def analyze(
    payload: AnalyzeRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Calculate BMI, BMR, TDEE, and target calories.
    Saves measurement to database for history tracking.
    """
    result = analyze_body(payload.model_dump())
    
    # Save measurement to database
    measurement = BodyMeasurement(
        user_id=user_id,
        height=payload.height,
        weight=payload.weight,
        age=payload.age,
        gender=payload.gender,
        bmi=result["bmi"],
        bmr=result["bmr"],
        tdee=result["tdee"],
        target_calories=result["target_calories"],
        body_status=result["body_status"]
    )
    db.add(measurement)
    db.commit()
    
    return result


@router.post("/comment")
def generate_body_comment(payload: AnalyzeRequest, user_id: int = Depends(get_current_user_id)):
    """
    Generate AI comment about user's body condition based on metrics.
    """
    _ = user_id
    analysis = analyze_body(payload.model_dump())
    
    prompt = (
        f"Phân tích tình trạng sức khỏe của người dùng dựa trên các chỉ số sau: "
        f"BMI: {analysis['bmi']}, BMR: {analysis['bmr']} kcal, TDEE: {analysis['tdee']} kcal, "
        f"Mục tiêu: {payload.goal}, Mức độ hoạt động: {payload.activity_level}, "
        f"Giới tính: {payload.gender}, Tuổi: {payload.age}. "
        f"Hãy đưa ra nhận xét ngắn gọn, tích cực và động viên bằng tiếng Việt (2-3 câu). "
        f"Trả về JSON với key 'comment' chứa đoạn nhận xét."
    )
    
    mock_comment = {
        "comment": (
            f"Dựa trên chỉ số BMI {analysis['bmi']:.1f}, bạn đang ở mức {analysis['body_status']}. "
            f"Với mục tiêu {payload.goal}, hãy duy trì chế độ tập luyện và dinh dưỡng phù hợp. "
            f"Bạn đang đi đúng hướng!"
        )
    }
    
    return generate_ai_json(prompt, mock_comment)


