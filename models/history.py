"""
History tracking models for workout plans, meal plans, and body measurements.

These models store historical data for users to view their progress over time.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship

from database import Base


class WorkoutHistory(Base):
    """
    Stores workout plans generated for users.
    """
    __tablename__ = "workout_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    plan_data = Column(JSON, nullable=False)
    goal = Column(String, nullable=False)
    activity_level = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    user = relationship("User", back_populates="workout_history")


class MealHistory(Base):
    """
    Stores meal plans generated for users.
    """
    __tablename__ = "meal_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    plan_data = Column(JSON, nullable=False)
    goal = Column(String, nullable=False)
    dietary_preference = Column(String, nullable=False)
    days = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    user = relationship("User", back_populates="meal_history")


class BodyMeasurement(Base):
    """
    Stores body measurements and calculated health metrics for users.
    """
    __tablename__ = "body_measurements"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    height = Column(Float, nullable=False)
    weight = Column(Float, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)
    bmi = Column(Float, nullable=False)
    bmr = Column(Float, nullable=False)
    tdee = Column(Float, nullable=False)
    target_calories = Column(Float, nullable=False)
    body_status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationship
    user = relationship("User", back_populates="body_measurements")
