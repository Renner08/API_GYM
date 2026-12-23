from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class ExerciseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=25)
    sets: int = Field(gt=0)
    reps: int = Field(gt=0)
    weight_kg: float = Field(default=0.0, ge=0.0,le=1200)
    rest_seconds: int = Field(ge=0, le=300)

    @field_validator("name", mode="before")
    @classmethod
    def clean_name(cls, value):
        if isinstance(value, str):
            return value.strip().capitalize()
        return value

class weightuptade(BaseModel):
    exercise_name: str
    new_weight_kg: float


class ExerciseWeightUpdateResponse(BaseModel):
    sheet_id: str
    exercise_name: str
    old_weight_kg: float
    new_weight_kg: float
    message: str


class WorkoutSheetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=25)
    exercises: list[ExerciseCreate] = Field(min_length=1)

    @field_validator("exercises")
    @classmethod
    def no_same_name(cls, value: list[ExerciseCreate]) -> list[ExerciseCreate]:
        names = [ex.name for ex in value]
        if len(names) != len(set(names)):
            raise ValueError("duplicate exercises are not allowed")
        return value


class WorkoutSheetResponse(WorkoutSheetCreate):
    id: str


class WorkoutLogCreate(BaseModel):
    sheet_id: str = Field(min_length=1)
    performed_at: datetime
    notes: str | None = Field(default=None, max_length=500)

    @field_validator("sheet_id", mode="before")
    @classmethod
    def clean_sheet_id(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class LoadProgressCreate(BaseModel):
    exercise_name: str = Field(min_length=1, max_length=25)
    weight_kg: float = Field(ge=0, le=1000)
    recorded_at: datetime


class ExerciseResponse(ExerciseCreate):
    id: str


class WorkoutLogResponse(WorkoutLogCreate):
    id: str


class LoadProgressResponse(LoadProgressCreate):
    id: str


class SignUpRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class ConfirmRequest(BaseModel):
    email: EmailStr
    code: str = Field(min_length=6, max_length=6)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1)