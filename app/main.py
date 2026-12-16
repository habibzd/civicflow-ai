import logging
from typing import Callable
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.classification import ClassificationError, parse_classification
from app.database import get_db
from app.llm import classify_with_llm
from app.models import Enquiry
from app.rules import heating_failure_with_young_children
from app.schemas import EnquiryCreate, EnquiryRead

logger = logging.getLogger("civicflow")

app = FastAPI(title="CivicFlow AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def get_classifier() -> Callable[[str], str]:
    return classify_with_llm


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(
    "/enquiries",
    response_model=EnquiryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_enquiry(
    payload: EnquiryCreate,
    db: Session = Depends(get_db),
    classifier: Callable[[str], str] = Depends(get_classifier),
):
    # R5: the safety rule runs first and never depends on the AI.
    urgent_rule_applies = heating_failure_with_young_children(payload.text)

    # R2: save before anything else. The default status is the safe one.
    enquiry = Enquiry(text=payload.text)
    if urgent_rule_applies:
        enquiry.category = "housing"
        enquiry.priority = "urgent"
        enquiry.reason = "heating_with_children"
    db.add(enquiry)
    db.commit()
    db.refresh(enquiry)

    # The decision is already saved and the AI cannot change it.
    if urgent_rule_applies:
        return enquiry

    # R3, R4, R6: ask the AI, accept only the exact format, otherwise fall back.
    try:
        result = parse_classification(classifier(payload.text))
    except ClassificationError as exc:
        enquiry.reason = "ai_failure"
        # Log the cause, never the enquiry text (it may contain personal data).
        logger.warning(
            "ai_failure for enquiry %s: %s (cause: %r)",
            enquiry.id,
            exc,
            exc.__cause__,
        )
    else:
        enquiry.category = result.category
        enquiry.priority = result.priority
        if result.priority == "urgent":
            enquiry.reason = "ai_urgent"
        else:
            enquiry.status = "classified"
            enquiry.reason = "ai_routine"

    db.commit()
    db.refresh(enquiry)
    return enquiry


@app.get("/enquiries/{enquiry_id}", response_model=EnquiryRead)
def get_enquiry(enquiry_id: UUID, db: Session = Depends(get_db)):
    enquiry = db.get(Enquiry, enquiry_id)
    if enquiry is None:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    return enquiry
