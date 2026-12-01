from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/quizzes", tags=["quizzes"])


@router.get("", response_model=list[schemas.QuizOut])
def list_quizzes(db: Session = Depends(get_db)):
    return db.query(models.Quiz).order_by(models.Quiz.date, models.Quiz.id).all()


@router.post("", response_model=schemas.QuizOut, status_code=201)
def create_quiz(data: schemas.QuizCreate, db: Session = Depends(get_db)):
    if not db.get(models.Topic, data.topic_id):
        raise HTTPException(404, "Topic not found")
    row = models.Quiz(**data.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row
