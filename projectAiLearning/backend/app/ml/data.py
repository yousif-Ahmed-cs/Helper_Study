"""Load raw study data from the project's SQLite database."""
import pandas as pd
from sqlalchemy import text
from ..database import engine


def _read_query(query: str, date_columns: list[str]) -> pd.DataFrame:
    # Use an explicit connection for compatibility with SQLAlchemy 2.x.
    with engine.connect() as connection:
        return pd.read_sql_query(text(query), connection, parse_dates=date_columns)


def load_sessions() -> pd.DataFrame:
    query = """
        SELECT s.id, s.date, s.minutes, s.focus_level,
               t.name AS topic, c.name AS course
        FROM study_sessions AS s
        JOIN topics AS t ON t.id = s.topic_id
        JOIN courses AS c ON c.id = t.course_id
        ORDER BY s.date, s.id
    """
    return _read_query(query, ["date"])


def load_quizzes() -> pd.DataFrame:
    query = """
        SELECT q.id, q.date, q.score, q.total,
               t.name AS topic, c.name AS course
        FROM quizzes AS q
        JOIN topics AS t ON t.id = q.topic_id
        JOIN courses AS c ON c.id = t.course_id
        ORDER BY q.date, q.id
    """
    return _read_query(query, ["date"])
