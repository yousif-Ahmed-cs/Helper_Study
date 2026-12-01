"""Conservative cleaning pipeline; raw database rows are never modified."""
from pathlib import Path
import pandas as pd

from .data import load_sessions, load_quizzes

MIN_SESSION_MINUTES = 5
MIN_QUIZ_TOTAL = 5
OUTPUT_DIR = Path(__file__).resolve().parents[2] / "data" / "processed"


def clean_sessions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = df.copy()
    reasons = []
    invalid = data["minutes"].isna() | (data["minutes"] < MIN_SESSION_MINUTES)
    if "focus_level" in data.columns:
        invalid |= data["focus_level"].isna() | ~data["focus_level"].between(1, 5)
    removed = data.loc[invalid].copy()
    if not removed.empty:
        removed["exclusion_reason"] = "minutes < 5 or invalid focus_level"
    cleaned = data.loc[~invalid].copy().reset_index(drop=True)
    return cleaned, removed


def clean_quizzes(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    data = df.copy()
    invalid_total = data["total"].isna() | (data["total"] < MIN_QUIZ_TOTAL)
    invalid_score = (
        data["score"].isna()
        | data["total"].isna()
        | (data["score"] < 0)
        | (data["score"] > data["total"])
    )
    invalid = invalid_total | invalid_score
    removed = data.loc[invalid].copy()
    if not removed.empty:
        removed["exclusion_reason"] = "total < 5 or score outside [0, total]"

    cleaned = data.loc[~invalid].copy()
    # Keep possible duplicates until a human confirms whether they are repeated submissions.
    duplicate_columns = ["date", "topic", "score", "total"]
    duplicate_mask = cleaned.duplicated(subset=duplicate_columns, keep=False)
    duplicate_review = cleaned.loc[duplicate_mask].sort_values(duplicate_columns).copy()
    cleaned["pct"] = cleaned["score"] / cleaned["total"]
    return cleaned.reset_index(drop=True), removed, duplicate_review


def load_clean():
    raw_sessions = load_sessions()
    raw_quizzes = load_quizzes()
    sessions, removed_sessions = clean_sessions(raw_sessions)
    quizzes, removed_quizzes, duplicate_review = clean_quizzes(raw_quizzes)
    return raw_sessions, raw_quizzes, sessions, quizzes, removed_sessions, removed_quizzes, duplicate_review


def main():
    (
        raw_sessions, raw_quizzes, sessions, quizzes,
        removed_sessions, removed_quizzes, duplicate_review,
    ) = load_clean()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sessions.to_csv(OUTPUT_DIR / "sessions_clean.csv", index=False)
    quizzes.to_csv(OUTPUT_DIR / "quizzes_clean.csv", index=False)
    removed_sessions.to_csv(OUTPUT_DIR / "sessions_excluded.csv", index=False)
    removed_quizzes.to_csv(OUTPUT_DIR / "quizzes_excluded.csv", index=False)
    duplicate_review.to_csv(OUTPUT_DIR / "quizzes_duplicate_review.csv", index=False)

    print(f"Sessions: {len(raw_sessions)} -> {len(sessions)} "
          f"(excluded {len(removed_sessions)})")
    print(f"Quizzes:  {len(raw_quizzes)} -> {len(quizzes)} "
          f"(excluded {len(removed_quizzes)})")
    print(f"Potential duplicate quizzes for manual review: {len(duplicate_review)}")
    print(f"Output folder: {OUTPUT_DIR}")
    print("Raw database records were not changed.")
    print("WARNING: seed/user provenance cannot be reliably separated with current schema.")


if __name__ == "__main__":
    main()
