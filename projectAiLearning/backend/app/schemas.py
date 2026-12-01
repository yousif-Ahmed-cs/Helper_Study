import datetime as dt
from pydantic import BaseModel, ConfigDict, Field, model_validator


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Courses ──
class CourseCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    color: str = "#7B5CFA"


class CourseOut(CourseCreate, ORM):
    id: int


# ── Topics ──
class TopicCreate(BaseModel):
    course_id: int
    name: str = Field(min_length=1, max_length=100)


class TopicOut(TopicCreate, ORM):
    id: int


# ── Study sessions ──
class SessionCreate(BaseModel):
    topic_id: int
    date: dt.date
    minutes: int = Field(gt=0, le=1440)
    focus_level: int = Field(ge=1, le=5)


class SessionOut(SessionCreate, ORM):
    id: int


# ── Quizzes ──
class QuizCreate(BaseModel):
    topic_id: int
    date: dt.date
    score: int = Field(ge=0)
    total: int = Field(gt=0)

    @model_validator(mode="after")
    def score_not_above_total(self):
        if self.score > self.total:
            raise ValueError("score can't be higher than total")
        return self


class QuizOut(QuizCreate, ORM):
    id: int
