"""حسابات الـ Dashboard: الـ streak والـ XP والبادجات والـ consistency."""
from datetime import date, timedelta
from sqlalchemy.orm import Session
from . import models


def streak(db: Session) -> int:
    dates = {d for (d,) in db.query(models.StudySession.date).distinct()}
    count, day = 0, date.today()
    while day in dates:
        count += 1
        day -= timedelta(days=1)
    return count


def avg_score(db: Session) -> int:
    quizzes = db.query(models.Quiz).all()
    if not quizzes:
        return 0
    return round(sum(q.score / q.total for q in quizzes) / len(quizzes) * 100)


def summary(db: Session) -> dict:
    minutes = sum(s.minutes for s in db.query(models.StudySession).all())
    return {"hours": round(minutes / 60), "avg_score": avg_score(db), "streak": streak(db)}


def overview(db: Session) -> dict:
    sessions = db.query(models.StudySession).all()
    quizzes = db.query(models.Quiz).all()
    today = date.today()
    week_start = today - timedelta(days=6)

    week = [s for s in sessions if s.date >= week_start]
    today_rows = [s for s in sessions if s.date == today]
    total_min = sum(s.minutes for s in sessions)
    st, avg = streak(db), avg_score(db)

    xp = total_min + len(quizzes) * 20
    level = xp // 1000 + 1
    perfect = sum(1 for q in quizzes if q.score == q.total)

    defs = [
        ("streak3", "On a roll", "Study 3 days in a row", "Flame", st, 3),
        ("streak7", "Week warrior", "Study 7 days in a row", "Zap", st, 7),
        ("hours10", "10 hours in", "Study for 10 hours total", "Clock", total_min / 60, 10),
        ("hours50", "50-hour club", "Study for 50 hours total", "Crown", total_min / 60, 50),
        ("quiz10", "Quiz regular", "Log 10 quizzes", "Target", len(quizzes), 10),
        ("perfect", "Perfect score", "Get full marks on a quiz", "Star", perfect, 1),
        ("brain75", "Big brain", "Reach a 75% quiz average", "Brain", avg, 75),
        ("lvl5", "Level 5", "Reach level 5", "Trophy", level, 5),
    ]
    badges = [
        {"id": i, "title": t, "desc": d, "icon": ic, "goal": g, "value": round(v), "earned": v >= g}
        for i, t, d, ic, v, g in defs
    ]
    return {
        "streak": st, "avg_score": avg, "xp": xp, "level": level,
        "level_pct": (xp % 1000) / 10, "coins": xp // 50,
        "week_hours": round(sum(s.minutes for s in week) / 60, 1),
        "week_sessions": len(week),
        "today_minutes": sum(s.minutes for s in today_rows),
        "today_sessions": len(today_rows),
        "badges": badges,
    }


def consistency(db: Session, range_: str) -> list[dict]:
    n = 7 if range_ == "week" else 30
    today = date.today()
    per_day: dict[date, int] = {}
    for s in db.query(models.StudySession).filter(models.StudySession.date >= today - timedelta(days=n - 1)):
        per_day[s.date] = per_day.get(s.date, 0) + s.minutes
    rows = []
    for i in range(n - 1, -1, -1):
        d = today - timedelta(days=i)
        label = d.strftime("%a") if range_ == "week" else d.strftime("%m-%d")
        rows.append({"label": label, "hours": round(per_day.get(d, 0) / 60, 1)})
    return rows
