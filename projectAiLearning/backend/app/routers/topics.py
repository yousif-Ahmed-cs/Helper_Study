from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/topics", tags=["topics"])


@router.get("", response_model=list[schemas.TopicOut])
def list_topics(db: Session = Depends(get_db)):
    return db.query(models.Topic).all()


@router.post("", response_model=schemas.TopicOut, status_code=201)
def create_topic(data: schemas.TopicCreate, db: Session = Depends(get_db)):
    if not db.get(models.Course, data.course_id):
        raise HTTPException(404, "Course not found")
    topic = models.Topic(**data.model_dump())
    db.add(topic)
    db.commit()
    db.refresh(topic)
    return topic
