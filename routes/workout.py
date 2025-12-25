"""
Route for AI-generated workout plans.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from auth.jwt_handler import get_current_user_id
from database import get_db
from models.history import WorkoutHistory
from services.ai_prompt import generate_ai_json

router = APIRouter(prefix="/generate-workout", tags=["workout"])


class WorkoutRequest(BaseModel):
    goal: str = Field(..., description="lose|maintain|gain")
    activity_level: str = Field(..., description="sedentary|light|moderate|active|very_active")
    gender: str


@router.post("")
def generate_workout(
    payload: WorkoutRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Return a 7-day workout plan. Uses Gemini AI when available, otherwise returns mock data.
    Saves the plan to database for history tracking.
    """
    prompt = (
        "Generate a 7-day structured JSON workout plan for the user. "
        "Fields per day: day, muscle_group, exercises (name, sets, reps, rest_time). "
        f"Goal: {payload.goal}. Activity level: {payload.activity_level}. Gender: {payload.gender}. "
        "Return ONLY valid JSON."
    )

    # Diverse exercise library for each muscle group
    exercise_library = {
        "Full Body": [
            {"name": "Burpees", "sets": 3, "reps": 12, "rest_time": "60s"},
            {"name": "Mountain Climbers", "sets": 3, "reps": 20, "rest_time": "45s"},
            {"name": "Jumping Jacks", "sets": 3, "reps": 30, "rest_time": "30s"},
            {"name": "Plank", "sets": 3, "reps": "45s", "rest_time": "60s"},
            {"name": "Squat Jumps", "sets": 3, "reps": 15, "rest_time": "60s"},
        ],
        "Upper": [
            {"name": "Push-ups", "sets": 4, "reps": 12, "rest_time": "60s"},
            {"name": "Pull-ups", "sets": 3, "reps": 8, "rest_time": "90s"},
            {"name": "Dumbbell Shoulder Press", "sets": 3, "reps": 10, "rest_time": "60s"},
            {"name": "Bent-over Rows", "sets": 3, "reps": 12, "rest_time": "75s"},
            {"name": "Tricep Dips", "sets": 3, "reps": 12, "rest_time": "60s"},
        ],
        "Lower": [
            {"name": "Squats", "sets": 4, "reps": 12, "rest_time": "90s"},
            {"name": "Lunges", "sets": 3, "reps": 12, "rest_time": "60s"},
            {"name": "Deadlifts", "sets": 3, "reps": 8, "rest_time": "120s"},
            {"name": "Leg Press", "sets": 3, "reps": 15, "rest_time": "90s"},
            {"name": "Calf Raises", "sets": 3, "reps": 20, "rest_time": "45s"},
        ],
        "Push": [
            {"name": "Bench Press", "sets": 4, "reps": 8, "rest_time": "120s"},
            {"name": "Overhead Press", "sets": 3, "reps": 10, "rest_time": "90s"},
            {"name": "Incline Dumbbell Press", "sets": 3, "reps": 10, "rest_time": "90s"},
            {"name": "Tricep Pushdowns", "sets": 3, "reps": 12, "rest_time": "60s"},
            {"name": "Dips", "sets": 3, "reps": 10, "rest_time": "90s"},
        ],
        "Pull": [
            {"name": "Pull-ups", "sets": 4, "reps": 8, "rest_time": "120s"},
            {"name": "Barbell Rows", "sets": 4, "reps": 10, "rest_time": "90s"},
            {"name": "Lat Pulldowns", "sets": 3, "reps": 12, "rest_time": "75s"},
            {"name": "Face Pulls", "sets": 3, "reps": 15, "rest_time": "60s"},
            {"name": "Bicep Curls", "sets": 3, "reps": 12, "rest_time": "60s"},
        ],
        "Legs": [
            {"name": "Back Squats", "sets": 4, "reps": 10, "rest_time": "120s"},
            {"name": "Romanian Deadlifts", "sets": 3, "reps": 10, "rest_time": "90s"},
            {"name": "Leg Curls", "sets": 3, "reps": 12, "rest_time": "75s"},
            {"name": "Leg Extensions", "sets": 3, "reps": 15, "rest_time": "60s"},
            {"name": "Walking Lunges", "sets": 3, "reps": 20, "rest_time": "60s"},
        ],
        "Core": [
            {"name": "Plank", "sets": 3, "reps": "60s", "rest_time": "60s"},
            {"name": "Russian Twists", "sets": 3, "reps": 20, "rest_time": "45s"},
            {"name": "Leg Raises", "sets": 3, "reps": 15, "rest_time": "60s"},
            {"name": "Bicycle Crunches", "sets": 3, "reps": 20, "rest_time": "45s"},
            {"name": "Dead Bug", "sets": 3, "reps": 12, "rest_time": "60s"},
        ],
    }

    groups = ["Full Body", "Upper", "Lower", "Push", "Pull", "Legs", "Core"]
    mock_plan = {
        "plan": [
            {
                "day": f"Ngày {i}",
                "muscle_group": group,
                "exercises": exercise_library.get(group, exercise_library["Full Body"]),
            }
            for i, group in enumerate(groups, start=1)
        ]
    }

    result = generate_ai_json(prompt, mock_plan)
    
    # Save workout plan to database
    workout_history = WorkoutHistory(
        user_id=user_id,
        plan_data=result,
        goal=payload.goal,
        activity_level=payload.activity_level
    )
    db.add(workout_history)
    db.commit()
    
    return result


