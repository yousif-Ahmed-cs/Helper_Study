"""Inspect suspicious records without changing the database."""
from app.ml.data import load_sessions, load_quizzes

sessions = load_sessions()
quizzes = load_quizzes()

print("Sessions shorter than 5 min:")
print(sessions.loc[sessions["minutes"] < 5].to_string(index=False), "\\n")

print("Quizzes with total < 5:")
print(quizzes.loc[quizzes["total"] < 5].to_string(index=False), "\\n")

duplicate_columns = ["date", "topic", "score", "total"]
duplicate_mask = quizzes.duplicated(subset=duplicate_columns, keep=False)
print("Potentially duplicate quizzes (review; not automatically deleted):")
print(
    quizzes.loc[duplicate_mask].sort_values(duplicate_columns).to_string(index=False),
    "\\n",
)

print("Sessions per month:")
if not sessions.empty:
    print(sessions.groupby(sessions["date"].dt.to_period("M")).size())
else:
    print("No sessions found.")

print("\\nNote: matching quiz fields do not prove duplicate submissions.")
print("The current schema has no source/provenance field to distinguish seed from user data.")
