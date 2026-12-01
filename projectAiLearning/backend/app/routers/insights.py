from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..ml import baseline

router = APIRouter(prefix="/insights", tags=["insights"])


@router.get("/weak-topics")
def weak_topics(db: Session = Depends(get_db)):
    return baseline.weak_topics(db)


@router.get("/study-plan")
def study_plan(db: Session = Depends(get_db)):
    return baseline.study_plan(db)
