from app.ml.data import load_sessions, load_quizzes

for name, df in [("sessions", load_sessions()), ("quizzes", load_quizzes())]:
    print(f"\n===== {name} =====")
    df.info()
    print(df.describe())
    print("\nMissing values:\n", df.isna().sum())
    cols = [c for c in df.columns if c != "id"]
    print("\nDuplicate rows:", df.duplicated(subset=cols).sum())