"""
Feature engineering for Smart Study AI.

Builds one training row per quiz attempt. Every predictor is calculated
strictly from records dated BEFORE that quiz, so the quiz being predicted
cannot leak into its own features.

Run from the backend directory:
    python -m app.ml.features

Outputs:
    data/processed/quiz_features.csv
"""

from pathlib import Path
from pyexpat import features

import pandas as pd

from .clean import load_clean


OUTPUT_DIR = Path("data/processed")
TARGET_THRESHOLD = 0.60
RECENT_DAYS = 30


def build_quiz_features(
    sessions: pd.DataFrame,
    quizzes: pd.DataFrame,
    target_threshold: float = TARGET_THRESHOLD,
    recent_days: int = RECENT_DAYS,
) -> pd.DataFrame:
    """Create historical features for each quiz using prior data only."""

    sessions = sessions.copy()
    quizzes = quizzes.copy()

    if sessions.empty or quizzes.empty:
        return pd.DataFrame()

    sessions["date"] = pd.to_datetime(sessions["date"], errors="coerce")
    quizzes["date"] = pd.to_datetime(quizzes["date"], errors="coerce")
    sessions = sessions.dropna(subset=["date", "topic", "course"])
    quizzes = quizzes.dropna(subset=["date", "topic", "course", "pct"])

    sessions["minutes"] = pd.to_numeric(sessions["minutes"], errors="coerce")
    sessions["focus_level"] = pd.to_numeric(sessions["focus_level"], errors="coerce")
    quizzes["pct"] = pd.to_numeric(quizzes["pct"], errors="coerce")
    sessions = sessions.dropna(subset=["minutes"])
    quizzes = quizzes.dropna(subset=["pct"])

    sessions = sessions.sort_values("date")
    quizzes = quizzes.sort_values(["date", "id"]).reset_index(drop=True)

    rows = []

    for _, quiz in quizzes.iterrows():
        quiz_date = quiz["date"]
        topic = quiz["topic"]
        course = quiz["course"]

        # Strictly earlier dates only. With date-only data, same-day activity
        # is excluded because its order relative to the quiz is unknown.
        prior_sessions = sessions[
            (sessions["course"] == course)
            & (sessions["topic"] == topic)
            & (sessions["date"] < quiz_date)
        ]
        prior_quizzes = quizzes[
            (quizzes["course"] == course)
            & (quizzes["topic"] == topic)
            & (quizzes["date"] < quiz_date)
        ]

        recent_start = quiz_date - pd.Timedelta(days=recent_days)
        recent_sessions = prior_sessions[prior_sessions["date"] >= recent_start]

        if prior_sessions.empty:
            days_since_review = float("nan")
        else:
            last_review = prior_sessions["date"].max()
            days_since_review = max(0, (quiz_date.normalize() - last_review.normalize()).days)

        avg_focus = (
            recent_sessions["focus_level"].mean()
            if not recent_sessions.empty
            else float("nan")
        )

        avg_prior_score = (
            prior_quizzes["pct"].mean()
            if not prior_quizzes.empty
            else float("nan")
        )

        rows.append(
            {
                "quiz_id": quiz["id"],
                "date": quiz_date,
                "course": course,
                "topic": topic,
                "total_study_minutes_30d": recent_sessions["minutes"].sum(),
                "sessions_count_30d": len(recent_sessions),
                "avg_focus_level_30d": avg_focus,
                "prior_avg_quiz_score": avg_prior_score,
                "prior_quiz_count": len(prior_quizzes),
                "days_since_last_review": days_since_review,
                # Label comes from the current quiz; it is NOT a feature.
                "target_low_score": int(float(quiz["pct"]) < target_threshold),
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    _, _, sessions, quizzes, _, _, _ = load_clean()
    features = build_quiz_features(sessions, quizzes)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / "quiz_features.csv"
    features.to_csv(output_path, index=False)

    print(f"Quiz attempts used: {len(features)}")
    print(f"Feature rows saved to: {output_path.resolve()}")

    if not features.empty:
        print("\nFeature preview:")
        print(features.head(10).to_string(index=False))
        print("\nTarget distribution (0 = score >= 60%, 1 = score < 60%):")
        print(features["target_low_score"].value_counts(dropna=False).sort_index())
        print("\nTarget percentages:")
        print(features["target_low_score"].value_counts(normalize=True).mul(100).round(2))

        print("\nMissing values:")
        print(features.isna().sum().to_string())

    print(
        "\nNote: the first quiz for a topic may have missing historical averages "
        "or review dates. These are meaningful 'no prior history' values; "
        "do not replace them with information from the current quiz."
    )
    print(
        "This creates a feature dataset for pipeline development. "
        "It does not mean the available seed/user data is sufficient "
        "for a reliable model."
    )


if __name__ == "__main__":
    main()
