from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
OUTPUT_DIR = ROOT / "outputs" / "tables"

def aggregate(df, group_cols):

    df = df.copy()

    metrics = {
        "effectiveness": "calculated_mean_normalized",
        "department": "department_mean_normalized",
        "campus": "campus_mean_normalized",
        "department_gap": "department_gap",
        "campus_gap": "campus_gap",
    }

    for name, column in metrics.items():
        df[f"{name}_numerator"] = (
            df[column] * df["valid_responses"]
        )

        df[f"{name}_denominator"] = (
            df["valid_responses"].where(df[column].notna(), 0)
        )

    aggregations = {
        "sections": ("section_id", "nunique"),
        "enrollment": ("enrollment", "sum"),
        "respondents": ("respondents", "sum"),
        "valid_responses": ("valid_responses", "sum"),
    }

    for name in metrics:
        aggregations[f"{name}_numerator"] = (
            f"{name}_numerator", "sum"
        )

        aggregations[f"{name}_denominator"] = (
            f"{name}_denominator", "sum"
        )

    result = df.groupby(
        group_cols, dropna=False
    ).agg(**aggregations).reset_index()

    for name in metrics:
        denominator = result[f"{name}_denominator"]

        result[name] = (
            result[f"{name}_numerator"]
            / denominator.where(denominator > 0)
        )

        result = result.drop(columns=[
            f"{name}_numerator",
            f"{name}_denominator",
        ])

    result["response_rate_pct"] = (
        100 * result["respondents"] / result["enrollment"]
    )

    return result


GROUPINGS = {
    "by_section": ["institution", "role", "section_id"],
    "by_role": ["institution", "role"],
    "by_term": ["institution", "role", "term_date", "term"],
    "by_course": ["institution", "role", "course_code"],
    "by_field": ["institution", "role", "field"],
    "by_level": ["institution", "role", "course_level"],
    "by_course_term": [
        "institution", "role", "course_code", "term_date", "term"
    ],
    "by_field_term": [
        "institution", "role", "field", "term_date", "term"
    ],
    "by_level_term": [
        "institution", "role", "course_level", "term_date", "term"
    ],
}

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ratings = pd.read_csv(
        DATA_DIR / "ratings_clean.csv",
        dtype={"course_number": str, "section": str},
        parse_dates=["term_date"],
    )

    overall = ratings[
        ratings["is_overall_effectiveness"]
        & (ratings["valid_responses"] > 0)
    ].copy()
    for name, columns in GROUPINGS.items():

        result = aggregate(overall, columns)

        result.to_csv(
            OUTPUT_DIR / f"{name}.csv",
            index=False,
        )

        print(f"\n{name}: {len(result)} observations")

        if name in ["by_role", "by_field", "by_level"]:
            print(result[columns + [
                "sections",
                "valid_responses",
                "effectiveness",
                "department",
                "campus",
            ]].round(2).to_string(index=False))
if __name__ == "__main__":
    main()