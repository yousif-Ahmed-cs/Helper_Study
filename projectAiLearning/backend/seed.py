"""بيملى الـ database ببيانات تجريبية. شغّله مرة واحدة: python seed.py"""
import random
from datetime import date, timedelta
from app.database import Base, SessionLocal, engine
from app import models

Base.metadata.create_all(bind=engine)
db = SessionLocal()

if db.query(models.Course).count():
    print("Database already has data. Delete study.db first if you want to re-seed.")
    raise SystemExit

random.seed(7)
data = {
    "Data Structures": ("#2BB594", ["Trees", "Graphs"]),
    "Databases": ("#5B7CFA", ["Normalization", "SQL Joins"]),
    "Operating Systems": ("#E5604D", ["Scheduling", "Deadlocks"]),
    "Linear Algebra": ("#B07CF0", ["Eigenvalues", "Matrix Rank"]),
}
topics = []
for name, (color, tnames) in data.items():
    c = models.Course(name=name, color=color)
    c.topics = [models.Topic(name=t) for t in tnames]
    db.add(c)
    topics += c.topics
db.flush()

today = date.today()
for i in range(83, -1, -1):
    if random.random() < 0.3 and i > 2:  # أيام راحة، وآخر 3 أيام دايمًا فيها مذاكرة
        continue
    db.add(models.StudySession(
        topic_id=random.choice(topics).id, date=today - timedelta(days=i),
        minutes=random.randint(30, 150), focus_level=random.randint(1, 5),
    ))

base = [0.82, 0.7, 0.55, 0.62, 0.45, 0.58, 0.75, 0.5]
for i in range(20):
    k = i % len(topics)
    score = round((base[k] + i / 20 * 0.15 + random.uniform(-0.1, 0.1)) * 10)
    db.add(models.Quiz(topic_id=topics[k].id, date=today - timedelta(days=80 - i * 4),
                       score=max(2, min(10, score)), total=10))
db.commit()
print("Seeded: 4 courses, 8 topics, sessions, quizzes.")
