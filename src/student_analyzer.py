"""Student record loading, grading and statistics."""
import pandas as pd

MARKS = {"assignment": 20, "midterm": 30, "final": 50}  # maximum marks
GRADE_THRESHOLDS = {"A": 90, "B": 80, "C": 70, "D": 60}  # minimum scores
PASS_MARK = 60


def assign_grade(score, thresholds=GRADE_THRESHOLDS):
    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100")
    for grade, minimum in sorted(thresholds.items(), key=lambda t: -t[1]):
        if score >= minimum:
            return grade
    return "F"


def status(score, pass_mark=PASS_MARK):
    return "Pass" if score >= pass_mark else "Fail"


def load_students(path="data/students.csv"):
    df = pd.read_csv(path, dtype={"student_id": str})
    missing = {"student_id", "student_name", "course", *MARKS} - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    for column, maximum in MARKS.items():
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if not df[column].between(0, maximum).all():
            raise ValueError(f"'{column}' must be a number from 0 to {maximum}")
    df["total"] = df[list(MARKS)].sum(axis=1)
    df["grade"] = df["total"].map(assign_grade)
    df["status"] = df["total"].map(status)
    return df


def summarise_students(df):
    """One row per student, averaged over all of their courses."""
    out = df.groupby(["student_id", "student_name"], as_index=False).agg(
        courses=("course", ", ".join), average=("total", "mean"))
    out["grade"] = out["average"].map(assign_grade)
    out["status"] = out["average"].map(status)
    return out


def class_statistics(df):
    students = summarise_students(df)
    return {
        "students": len(students),
        "class_average": round(float(df["total"].mean()), 2),
        "median": float(df["total"].median()),
        "top_student": students.loc[students["average"].idxmax()].to_dict(),
        "failed": students[students["status"] == "Fail"],
    }
