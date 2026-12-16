from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Enquiry
from app.schemas import EnquiryCreate, EnquiryRead

app = FastAPI(title="CivicFlow AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post(
    "/enquiries",
    response_model=EnquiryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_enquiry(payload: EnquiryCreate, db: Session = Depends(get_db)):
    enquiry = Enquiry(text=payload.text)
    db.add(enquiry)
    db.commit()
    db.refresh(enquiry)
    return enquiry


@app.get("/enquiries/{enquiry_id}", response_model=EnquiryRead)
def get_enquiry(enquiry_id: UUID, db: Session = Depends(get_db)):
    enquiry = db.get(Enquiry, enquiry_id)
    if enquiry is None:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    return enquiry
