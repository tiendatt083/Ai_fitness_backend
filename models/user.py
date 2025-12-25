"""
User ORM model definition.

This file defines:
- SQLAlchemy `User` model mapped to the `users` table.
- Pydantic schemas for request/response payloads.
"""

from typing import Optional

from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    """
    SQLAlchemy ORM model for application users.
    Passwords are stored as securely hashed strings (never plain text).
    """

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)

    # Relationships to history tables
    workout_history = relationship("WorkoutHistory", back_populates="user", lazy="dynamic")
    meal_history = relationship("MealHistory", back_populates="user", lazy="dynamic")
    body_measurements = relationship("BodyMeasurement", back_populates="user", lazy="dynamic")


# -----------------------------
# Pydantic schemas
# -----------------------------


class UserCreate(BaseModel):
    """
    Schema for user registration.

    Simplified: only name, email, password.
    Age and gender will be set to backend defaults.
    """

    name: str = Field(..., description="Full name of the user")
    email: EmailStr
    password: str = Field(..., min_length=6)


class UserLogin(BaseModel):
    """
    Schema for user login.
    """

    email: EmailStr
    password: str


class UserRead(BaseModel):
    """
    Schema for reading user data (without password).
    """

    id: int
    name: str
    email: EmailStr
    age: int
    gender: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    """
    Schema for JWT access token responses.
    """

    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """
    Data stored inside the JWT.
    """

    user_id: Optional[int] = None


