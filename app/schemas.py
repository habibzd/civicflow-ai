from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator

MAX_LENGTH = 2000


class EnquiryCreate(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("text must not be empty or only whitespace")
        if len(value) > MAX_LENGTH:
            raise ValueError(f"text must be at most {MAX_LENGTH} characters")
        return value


class EnquiryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    text: str
    category: str | None
    priority: str | None
    status: str
    reason: str | None
    created_at: datetime
