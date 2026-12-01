from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("", response_model=list[schemas.SessionOut])
def list_sessions(db: Session = Depends(get_db)):
    # الأحدث الأول
    return db.query(models.StudySession).order_by(models.StudySession.date.desc(), models.StudySession.id.desc()).all()


@router.post("", response_model=schemas.SessionOut, status_code=201)
def create_session(data: schemas.SessionCreate, db: Session = Depends(get_db)):
    if not db.get(models.Topic, data.topic_id):
        raise HTTPException(404, "Topic not found")
    row = models.StudySession(**data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
