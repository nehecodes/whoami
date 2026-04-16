from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class ProfileCreate(BaseModel):
    name: str


class ProfileFull(BaseModel):
    id: UUID
    name: str
    gender: str
    gender_probability: float
    sample_size: int
    age: int
    age_group: str
    country_id: str
    country_probability: float
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileSummary(BaseModel):
    id: UUID
    name: str
    gender: str
    age: int
    age_group: str
    country_id: str

    model_config = {"from_attributes": True}


class SuccessResponse(BaseModel):
    status: str = "success"
    data: ProfileFull


class SuccessExistsResponse(BaseModel):
    status: str = "success"
    message: str = "Profile already exists"
    data: ProfileFull


class ListResponse(BaseModel):
    status: str = "success"
    count: int
    data: list[ProfileSummary]


class ErrorResponse(BaseModel):
    status: str = "error"
    message: str
