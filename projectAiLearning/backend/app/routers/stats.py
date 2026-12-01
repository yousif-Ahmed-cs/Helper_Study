from typing import Literal
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .. import stats_logic
from ..database import get_db

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    return stats_logic.summary(db)


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    return stats_logic.overview(db)


@router.get("/consistency")
def get_consistency(range: Literal["week", "month"] = "week", db: Session = Depends(get_db)):
    return stats_logic.consistency(db, range)
