import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "src")
)

from clean import term_date, classify_course, normalize_scores
from analyze import aggregate
from analyze_comments import clean_text, tokenize, bigrams
from parsers.ucr import extract_metadata, parse_stats


def test_term_dates():
    assert term_date("Fall 2020") == pd.Timestamp("2020-09-01")
    assert term_date("Winter 2024") == pd.Timestamp("2024-01-01")
    assert term_date("Summer Session A 2022") == pd.Timestamp("2022-06-01")
    assert term_date("Summer Session B 2025") == pd.Timestamp("2025-08-01")


def test_course_classification():
    df = pd.DataFrame({
        "institution": ["UCR", "UCR", "BU", "UCR"],
        "subject": ["ECON", "ECON", "ECON", "ECON"],
        "course_number": ["105B", "108", "315", "999"],
        "term": ["Fall 2020"] * 4,
    })

    result = classify_course(df)

    assert result["field"].tolist() == [
        "Macroeconomics",
        "Econometrics/Statistics",
        "Microeconomics",
        "Unclassified",
    ]

    assert result["course_level"].tolist() == [
        "Intermediate",
        "Intermediate",
        "Advanced",
        "Unclassified",
    ]


def test_normalization():
    df = pd.DataFrame({
        "scale_min": [1, 1, 1],
        "scale_max": [7, 7, 5],
        "course_mean": [1, 7, 3],
        "calculated_mean": [1, 7, 3],
        "department_mean": [4, 6, float("nan")],
        "campus_mean": [4, 7, float("nan")],
        "instrument": ["discussion", "laboratory", "faculty"],
        "question_number": [17, 19, 12],
    })

    result = normalize_scores(df)

    assert result["calculated_mean_normalized"].tolist() == [
        0, 100, 50
    ]

    assert result.loc[0, "department_gap"] == pytest.approx(-50)
    assert result.loc[1, "campus_gap"] == pytest.approx(0)
    assert pd.isna(result.loc[2, "department_gap"])
    assert result["is_overall_effectiveness"].all()


def test_weighted_aggregation():
    df = pd.DataFrame({
        "role": ["TA", "TA"],
        "section_id": ["A", "B"],
        "enrollment": [20, 40],
        "respondents": [5, 15],
        "valid_responses": [5, 15],
        "calculated_mean_normalized": [60, 100],
        "department_mean_normalized": [70, 90],
        "campus_mean_normalized": [80, 80],
        "department_gap": [-10, 10],
        "campus_gap": [-20, 20],
    })

    result = aggregate(df, ["role"]).iloc[0]

    assert result["effectiveness"] == pytest.approx(90)
    assert result["department"] == pytest.approx(85)
    assert result["campus"] == pytest.approx(80)
    assert result["department_gap"] == pytest.approx(5)
    assert result["campus_gap"] == pytest.approx(10)
    assert result["sections"] == 2
    assert result["valid_responses"] == 20
    assert result["response_rate_pct"] == pytest.approx(100 / 3)


def test_missing_benchmark():
    df = pd.DataFrame({
        "role": ["TA", "TA"],
        "section_id": ["A", "B"],
        "enrollment": [20, 20],
        "respondents": [5, 5],
        "valid_responses": [5, 5],
        "calculated_mean_normalized": [80, 90],
        "department_mean_normalized": [75, float("nan")],
        "campus_mean_normalized": [float("nan")] * 2,
        "department_gap": [5, float("nan")],
        "campus_gap": [float("nan")] * 2,
    })

    result = aggregate(df, ["role"]).iloc[0]

    assert result["department"] == pytest.approx(75)
    assert result["department_gap"] == pytest.approx(5)
    assert pd.isna(result["campus"])


def test_text_cleaning():
    assert clean_text("  HELPFUL!   Clear.  ") == "helpful clear"


def test_possessive_names():
    assert tokenize("David's explanations were helpful.") == [
        "explanations", "helpful"
    ]

    assert tokenize("David’s explanations were helpful.") == [
        "explanations", "helpful"
    ]


def test_stopwords():
    assert tokenize("The professor helped us understand.") == [
        "helped", "understand"
    ]


def test_bigrams():
    assert bigrams(["clear", "helpful", "examples"]) == [
        "clear helpful",
        "helpful examples",
    ]

    assert bigrams(["helpful"]) == []
    assert bigrams([]) == []


def test_metadata_extraction():
    text = (
        "Discussion Courses - Fall 2025\n"
        "Course: ECON 105A Section: 001 - Intermediate Macro\n"
        "Instructor: Example Instructor\n"
        "Enrollment: 20\n"
        "Respondents: 5\n"
        "Response Rate: 25%\n"
    )

    result = extract_metadata(text, Path("synthetic_stats.pdf"))

    assert result["institution"] == "UCR"
    assert result["role"] == "TA"
    assert result["instrument"] == "discussion"
    assert result["scale_max"] == 7
    assert result["course_number"] == "105A"
    assert result["enrollment"] == 20
    assert result["respondents"] == 5
    assert result["response_rate_pct"] == 25


def test_rating_extraction(monkeypatch):
    header = (
        "Discussion Courses - Fall 2025\n"
        "Course: ECON 105A Section: 001 - Intermediate Macro\n"
        "Instructor: Example Instructor\n"
        "Enrollment: 20\n"
        "Respondents: 5\n"
        "Response Rate: 25%\n"
    )

    rows = [
        f"{i} Example question "
        "3 2 0 0 0 0 0 0 "
        "6.6 0.5 80 6.2 0.6 85 6.3 0.6"
        for i in range(1, 18)
    ]

    text = header + "\n".join(rows)

    monkeypatch.setattr(
        "parsers.ucr.extract_text",
        lambda path: text,
    )

    metadata, results = parse_stats(
        Path("synthetic_stats.pdf")
    )

    assert len(results) == 17
    assert results[0]["rating_7"] == 3
    assert results[0]["rating_6"] == 2
    assert results[0]["valid_responses"] == 5
    assert results[0]["calculated_mean"] == pytest.approx(6.6)
    assert results[0]["department_mean"] == pytest.approx(6.2)
    assert results[0]["campus_mean"] == pytest.approx(6.3)