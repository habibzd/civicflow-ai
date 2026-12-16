import json
from typing import Literal

from pydantic import BaseModel, ConfigDict, ValidationError


class ClassificationError(Exception):
    """The AI output was unusable, or the AI service failed."""


class Classification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: Literal["housing", "waste", "highways", "other"]
    priority: Literal["routine", "urgent"]


def parse_classification(raw: str) -> Classification:
    """Accept exactly the agreed JSON shape and nothing else."""
    try:
        data = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise ClassificationError("AI output was not valid JSON") from exc

    try:
        return Classification.model_validate(data)
    except ValidationError as exc:
        raise ClassificationError("AI output did not match the required format") from exc
