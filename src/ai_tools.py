"""Academic tools the model can call."""
import json
import re

from src.student_analyzer import PASS_MARK, summarise_students


def _find(student_id, df):
    student_id = str(student_id or "").strip().upper()
    if not re.fullmatch(r"S\d{3}", student_id):
        return {"error": "Invalid student ID. Use the format S001."}
    rows = summarise_students(df[df["student_id"] == student_id])
    if rows.empty:
        return {"error": f"No student found with ID {student_id}."}
    return rows.iloc[0].to_dict()


def calculate_student_average(student_id, df):
    s = _find(student_id, df)
    if "error" in s:
        return s
    return {"student_name": s["student_name"], "course": s["courses"],
            "average": round(float(s["average"]), 2), "grade": s["grade"]}


def check_passing_status(student_id, df):
    s = _find(student_id, df)
    if "error" in s:
        return s
    average = round(float(s["average"]), 2)
    relation = "meets" if average >= PASS_MARK else "is below"
    return {"student_name": s["student_name"], "average": average, "status": s["status"],
            "explanation": f"Average {average} {relation} the pass mark of {PASS_MARK}."}


FUNCTIONS = {f.__name__: f for f in (calculate_student_average, check_passing_status)}

TOOLS = [{"type": "function", "function": {
    "name": name, "description": description,
    "parameters": {"type": "object", "required": ["student_id"],
                   "properties": {"student_id": {"type": "string", "description": "e.g. S001"}}}}}
    for name, description in [
        ("calculate_student_average", "Get a student's name, courses, average and grade."),
        ("check_passing_status", "Check whether a student is passing, with the reason.")]]


def run_tool(name, arguments, df):
    """Run a tool requested by the model; errors are returned, not raised."""
    try:
        return FUNCTIONS[name](json.loads(arguments)["student_id"], df)
    except (KeyError, TypeError, json.JSONDecodeError):
        return {"error": "Invalid tool request."}
