import pytest
from src import student_analyzer as sa

df = sa.load_students()


def test_csv_loading():
    """At least 20 students load from several courses"""
    assert df.student_id.nunique() >= 20 and df.course.nunique() >= 4


def test_average():
    """S001 averages 92.5 over two courses"""
    s = sa.summarise_students(df).set_index("student_id").loc["S001"]
    assert s.average == 92.5


@pytest.mark.parametrize("score,grade", [(90, "A"), (89.5, "B"), (70, "C"), (60, "D"), (59.9, "F")])
def test_grade(score, grade):
    """Grade follows the configured thresholds"""
    assert sa.assign_grade(score) == grade


def test_pass_fail():
    """60 passes and 59 fails"""
    assert (sa.status(60), sa.status(59)) == ("Pass", "Fail")


def test_statistics():
    """Top student is S006 and S004 is listed as failed"""
    stats = sa.class_statistics(df)
    assert stats["top_student"]["student_id"] == "S006"
    assert "S004" in set(stats["failed"].student_id)


def test_bad_marks(tmp_path):
    """Out-of-range marks are rejected"""
    path = tmp_path / "bad.csv"
    path.write_text("student_id,student_name,course,assignment,midterm,final\nS1,A,B,99,1,1\n")
    with pytest.raises(ValueError):
        sa.load_students(path)
