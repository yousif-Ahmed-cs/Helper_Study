
"""Baseline rule-based weakness scoring."""

from datetime import date
from sqlalchemy.orm import Session
from .. import models

WEAK_BELOW = 65
STALE_AFTER_DAYS = 7

SCORE_WEIGHT = 0.70
TIME_WEIGHT = 0.30


def weak_topics(db: Session) -> list[dict]:
    out = []

    for t in db.query(models.Topic).all():
        qs = db.query(models.Quiz).filter_by(topic_id=t.id).all()

        avg = (
            sum(q.score / q.total for q in qs) / len(qs)
            if qs else 0
        )

        last = max(
            (
                s.date for s in db.query(models.StudySession)
                .filter_by(topic_id=t.id)
            ),
            default=None
        )

        gap = (date.today() - last).days if last else 99
        avg_pct = round(avg * 100)

        time_score = min(100, gap * 10)

        weakness_score = round(
            SCORE_WEIGHT * (100 - avg_pct)
            + TIME_WEIGHT * time_score
        )

        if avg_pct < WEAK_BELOW or gap > STALE_AFTER_DAYS:
            out.append({
                "topic": t.name,
                "course": t.course.name,
                "color": t.course.color,
                "avg_score": avg_pct,
                "days_since_review": gap,
                "weakness_score": weakness_score,
            })

    return sorted(
        out,
        key=lambda x: x["weakness_score"],
        reverse=True
    )


def study_plan(db: Session) -> list[dict]:
    weak = weak_topics(db)

    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    plan = []

    for i, day in enumerate(days):
        items = []

        if weak:
            for k, minutes in enumerate((60, 40)):
                w = weak[(i * 2 + k) % len(weak)]

                items.append({
                    "topic": w["topic"],
                    "color": w["color"],
                    "minutes": minutes,
                })

        plan.append({"day": day, "items": items})

    return plan
