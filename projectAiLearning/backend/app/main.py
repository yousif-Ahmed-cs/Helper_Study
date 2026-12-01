from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from . import models  # noqa: F401  (عشان الجداول تتسجل قبل create_all)
from .routers import courses, topics, sessions, quizzes, stats, insights, planner

Base.metadata.create_all(bind=engine)  # بيعمل الجداول لو مش موجودة

app = FastAPI(title="Smart Study AI")

# عشان الـ React على localhost:5173 يقدر يكلّم الـ API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(courses.router)
app.include_router(topics.router)
app.include_router(sessions.router)
app.include_router(quizzes.router)
app.include_router(stats.router)
app.include_router(insights.router)
app.include_router(planner.router)
